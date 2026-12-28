// Minimal offline CLAP host. Each session file holds a real descriptor ID + opaque state.
#include <clap.h>
#include <dlfcn.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <memory>
#include <stdexcept>
#include <string>
#include <thread>

#define CHECK(x) do { if (!(x)) throw std::runtime_error(#x); } while (false)

static const std::string id = "com.brummer10.ToneShiftEQ";
static const auto noop = [](const clap_host_t*) {};
static const clap_host_t host = {
    CLAP_VERSION_INIT, nullptr, "offline fixture", "FOSS Plugins", "", "1",
    [](const clap_host_t*, const char*) -> const void* { return nullptr; }, noop, noop, noop
};

struct Module {
    std::string path;
    void* handle;
    const clap_plugin_entry_t* entry;
    const clap_plugin_factory_t* factory;
    Module(const char* path, bool old) : path(path) {
        std::fprintf(stderr, "load %s\n", path);
        handle = dlopen(path, RTLD_LOCAL | RTLD_NOW);
        CHECK(handle);
        entry = static_cast<const clap_plugin_entry_t*>(dlsym(handle, "clap_entry"));
        CHECK(entry && entry->init(path));
        factory = static_cast<const clap_plugin_factory_t*>(entry->get_factory(CLAP_PLUGIN_FACTORY_ID));
        unsigned count = old ? 2 : 1;
        CHECK(factory && factory->get_plugin_count(factory) == count);
        for (unsigned i = 0; i < count; ++i) {
            auto d = factory->get_plugin_descriptor(factory, i);
            CHECK(d && d->id == id + (old ? (i ? ".Live" : ".Master") : ""));
            CHECK(std::string(d->name) == (old ? (i ? "ToneShift-EQ12L" : "ToneShift-EQ12M") : "ToneShift EQ 2.0"));
        }
    }
    ~Module() {
        std::fprintf(stderr, "deinit %s\n", path.c_str());
        entry->deinit();
        dlclose(handle);
        std::fprintf(stderr, "unloaded %s\n", path.c_str());
    }
};

struct Instance {
    const clap_plugin_t* p;
    const clap_plugin_params_t* params;
    const clap_plugin_state_t* state;
    const clap_plugin_latency_t* latency;
    static constexpr clap_id gain = 35; // Band 6 gain
    const std::string uid;
    const int rate, mode;
    void mark(const char* phase) const {
        std::fprintf(stderr, "%s mode=%d rate=%d %s\n", uid.c_str(), mode, rate, phase);
        std::fflush(stderr);
    }
    Instance(Module& m, std::string uid, int rate, int mode, const char* session = nullptr)
        : uid(uid), rate(rate), mode(mode) {
        mark("construct");
        std::ifstream file;
        if (session) {
            file.open(session, std::ios::binary);
            std::string saved;
            CHECK(std::getline(file, saved) && saved == uid);
            uid = saved;
        }
        mark("create");
        p = m.factory->create_plugin(m.factory, &host, uid.c_str());
        mark("init");
        CHECK(p && p->init(p) && uid == p->desc->id);
        params = static_cast<const clap_plugin_params_t*>(p->get_extension(p, CLAP_EXT_PARAMS));
        state = static_cast<const clap_plugin_state_t*>(p->get_extension(p, CLAP_EXT_STATE));
        latency = static_cast<const clap_plugin_latency_t*>(p->get_extension(p, CLAP_EXT_LATENCY));
        CHECK(params && state && latency);
        if (session) {
            clap_istream_t stream{&file, [](const clap_istream_t* s, void* dest, uint64_t n) -> int64_t {
                auto& f = *static_cast<std::ifstream*>(s->ctx);
                f.read(static_cast<char*>(dest), n);
                return f.gcount();
            }};
            mark("load state");
            CHECK(state->load(p, &stream));
        }
        mark("activate");
        CHECK(p->activate(p, rate, 1, 1024));
        mark("activated");
        clap_param_info_t info{};
        CHECK(params->get_info(p, gain, &info) && info.id == gain);
    }
    ~Instance() {
        mark("deactivate");
        p->deactivate(p);
        mark("destroy");
        p->destroy(p);
        mark("destroyed");
    }
    void save(const char* path) {
        mark("save state");
        std::ofstream file(path, std::ios::binary);
        file << p->desc->id << '\n';
        clap_ostream_t stream{&file, [](const clap_ostream_t* s, const void* data, uint64_t n) -> int64_t {
            auto& f = *static_cast<std::ofstream*>(s->ctx);
            f.write(static_cast<const char*>(data), n);
            return f ? static_cast<int64_t>(n) : -1;
        }};
        CHECK(state->save(p, &stream) && file.good());
        file.close();
        CHECK(file.good());
    }
    double value(clap_id key) {
        double v;
        CHECK(params->get_value(p, key, &v));
        return v;
    }
    void verify(double db) {
        mark("verify gain and mode");
        CHECK(value(gain) == db && value(84) == mode);
        mark("verified");
    }
    void render(double db, int expected, int offset = 17) {
        mark("render");
        const auto reported = latency->get(p);
        mark("start processing");
        CHECK(p->start_processing(p));
        clap_event_param_value_t ev[2]{};
        for (int i : {0, 1}) {
            ev[i].header.size = sizeof(ev[i]);
            ev[i].header.type = CLAP_EVENT_PARAM_VALUE;
            ev[i].param_id = i ? gain : 84; // Explicit FFT / biquad / SVF selection.
            ev[i].value = i ? db : mode;
            ev[i].note_id = ev[i].port_index = ev[i].channel = ev[i].key = -1;
        }
        clap_input_events_t in{ev,
            [](const clap_input_events_t* e) -> uint32_t { return e->ctx ? 2 : 0; },
            [](const clap_input_events_t* e, uint32_t i) { return &static_cast<const clap_event_param_value_t*>(e->ctx)[i].header; }};
        clap_output_events_t out{nullptr, [](const clap_output_events_t*, const clap_event_header_t*) { return true; }};
        float signal[2][1024]{}, side[2][1024]{}, result[2][1024]{};
        float *x[] = {signal[0], signal[1]}, *sc[] = {side[0], side[1]}, *y[] = {result[0], result[1]};
        clap_audio_buffer_t inputs[2]{}, output{};
        inputs[0].data32 = x; inputs[1].data32 = sc; output.data32 = y;
        inputs[0].channel_count = inputs[1].channel_count = output.channel_count = 2;
        clap_process_t block{};
        block.audio_inputs = inputs; block.audio_inputs_count = 2;
        block.audio_outputs = &output; block.audio_outputs_count = 1;
        block.in_events = &in; block.out_events = &out;
        const int sizes[] = {1, 17, 64, 128, 256, 511, 1024};
        const int impulse = 32768 + offset;
        int first[] = {-1, -1};
        double tail[] = {0, 0};
        mark("process blocks");
        for (int pos = 0, b = 0; pos < impulse + 4608; ++b) {
            int n = sizes[b % 7];
            block.steady_time = -1;
            block.frames_count = n;
            for (int c : {0, 1}) {
                std::fill_n(x[c], n, 0.f);
                std::fill_n(y[c], n, NAN);
                if (pos <= impulse && impulse < pos + n) x[c][impulse - pos] = 0.25f;
            }
            CHECK(p->process(p, &block) != CLAP_PROCESS_ERROR);
            in.ctx = nullptr;
            for (int i = 0; i < n; ++i) {
                CHECK(std::isfinite(y[0][i]) && std::isfinite(y[1][i]));
                for (int c : {0, 1}) {
                    if (first[c] < 0 && std::abs(y[c][i]) > 1e-5) first[c] = pos + i;
                    if (pos + i > impulse + expected) tail[c] += std::abs(y[c][i]);
                }
            }
            // Give the asynchronous IR designer wall time before measuring.
            if (pos < 16384) std::this_thread::sleep_for(std::chrono::duration<double>(double(n) / rate));
            pos += n;
        }
        mark("stop processing");
        p->stop_processing(p);
        for (int c : {0, 1}) {
            std::printf("%s mode=%d rate=%d raw=%d declared=%u tail=%g channel=%d offset=%d\n",
                        p->desc->id, mode, rate, first[c] - impulse, reported, tail[c], c, offset);
            std::fflush(stdout);
            CHECK(first[c] - impulse == expected && reported == unsigned(expected));
            CHECK(tail[c] > 1e-4);
        }
        verify(db);
    }
};

int main(int argc, char** argv) {
    std::setvbuf(stderr, nullptr, _IONBF, 0);
    if (argc == 7 && std::string(argv[1]) == "case") {
        const std::string kind = argv[3];
        const int rate = std::stoi(argv[4]), mode = std::stoi(argv[5]), offset = std::stoi(argv[6]);
        CHECK(rate == 44100 || rate == 48000 || rate == 96000);
        CHECK(offset == 0 || offset == 17 || offset == 127);
        CHECK((kind == "Master" && mode == 0) || (kind == "Live" && mode == 1) ||
              (kind == "v2" && mode >= 0 && mode <= 2));
        Module module(argv[2], kind != "v2");
        Instance probe(module, kind == "v2" ? id : id + "." + kind, rate, mode);
        probe.render(kind == "v2" ? -9 : 6, kind == "Master" ? 128 : 0, offset);
        return 0;
    }
    CHECK(argc == 2 || argc == 3 || (argc == 4 && std::string(argv[3]) == "reopen"));
    Module old(argv[1], true);
    if (argc == 2) {
        Instance master(old, id + ".Master", 48000, 0);
        master.render(6, 128);
        master.save("old-only");
        Instance live(old, id + ".Live", 48000, 1);
        live.render(3, 0);
        live.save("live-only");
        return 0;
    }
    Module next(argv[2], false);
    if (argc == 4) {
        Instance a(old, id + ".Master", 48000, 0, "both-old"), b(next, id, 48000, 0, "both-new");
        Instance live(old, id + ".Live", 48000, 1, "both-live"), svf(next, id, 48000, 2, "both-svf");
        a.verify(6);
        b.verify(-9);
        live.verify(3);
        svf.verify(-9);
        return 0;
    }
    Instance a(old, id + ".Master", 48000, 0, "old-only");
    Instance live(old, id + ".Live", 48000, 1, "live-only");
    a.verify(6);
    live.verify(3);
    for (int rate : {44100, 48000, 96000}) {
        Instance control(old, id + ".Master", rate, 0);
        control.render(6, 128);
        for (int mode : {0, 1, 2}) {
            Instance b(next, id, rate, mode);
            b.render(-9, 0);
            a.verify(6);
            live.verify(3);
            if (rate == 48000 && mode == 0) {
                a.save("both-old");
                live.save("both-live");
                b.save("both-new");
            }
            if (rate == 48000 && mode == 2) b.save("both-svf");
        }
    }
}
