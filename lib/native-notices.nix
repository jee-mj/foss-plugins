# Exact source texts only. See docs/release/NOTICE-LEDGER.md for coverage and holds.
{ lib, juceSource ? null }:
let
  from = root: prefix: files: lib.concatStrings (lib.mapAttrsToList (path: digest: ''
    test -f "${root}/${path}" && test ! -L "${root}/${path}" || exit 1
    printf '%s  %s\n' '${digest}' "${root}/${path}" | sha256sum --check --quiet - || exit 1
    install -Dm644 "${root}/${path}" "$out/share/licenses/$pname/${prefix}${path}" || exit 1
  '') files);
  project = from "$src" "";
  gpl = project { LICENSE = "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"; };
  mts = "481d4c320dc5c1a7f5b4604c8e9a08ac7710e73291b177c468ab69e0fe158837";
  framework = from juceSource "JUCE/";
  sdk = "modules/juce_audio_processors_headless/format_types";
  png = "bf5e22b9dce8464064ae17a48ea1133c3369ac9e1d80ef9e320e5219aa14ea9b";
  juce8 = framework {
    "LICENSE.md" = "2633539bb26d244f0966fbc4df59400ea99bdf575fa96291851c1c3ff3456146";
    "${sdk}/VST3_SDK/LICENSE.txt" = "d6115b263faa1cdf8c7372d70889c833dde1cec95252e7ee93e4f7d599ec96ca";
    "modules/juce_graphics/image_formats/pnglib/LICENSE" = png;
    "modules/juce_graphics/image_formats/jpglib/README" = "8802105e93b079f950844e412daab05156b5ef30acc6cbd0a59a287e6cd6cb7d";
    "modules/juce_graphics/fonts/harfbuzz/COPYING" = "ba8f810f2455c2f08e2d56bb49b72f37fcf68f1f4fade38977cfd7372050ad64";
    "modules/juce_graphics/unicode/sheenbidi/LICENSE" = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30";
    "modules/juce_core/zip/zlib/LICENSE" = "8545e90fe8d2bc6b8b8e9f4caecd2d9215727dbd1c153c7adeedfbaaea51f38b";
    "modules/juce_audio_formats/codecs/flac/Flac Licence.txt" = "123926094aa97c30e346c23a12a453b7063c56e6c414e342dd5ae0fea13bd77d";
    "modules/juce_audio_formats/codecs/oggvorbis/Ogg Vorbis Licence.txt" = "62d5ce5c59484dc99e462ec8f815bfc76f64a2e4759500c14beaf3772a7d1181";
  };
  lilv = "e06562d6bcf0341b2ac2ad0f0ca36801d2ebf388d5ef297011625e4c36e963f0";
  lv2 = framework {
    "${sdk}/LV2_SDK/lilv/COPYING" = lilv;
    "${sdk}/LV2_SDK/serd/COPYING" = lilv;
    "${sdk}/LV2_SDK/sord/COPYING" = lilv;
    "${sdk}/LV2_SDK/lv2/COPYING" = "0b0b07d852e3ce7fa04986e141f73001bd7f260683968f0a19e02dbcc4131aa6";
    "${sdk}/LV2_SDK/sratom/COPYING" = "3fc429d6b944fa20306357196a28bb4dd7c25e2d67edebec771f44de5bd7f9e8";
  };
  clap = root: from root "clap-juce-extensions/" {
    "LICENSE.md" = "ee3bd73591efbb9272e28d066fc430790a1e9eeb75b6658864f4377fe79dc558";
    "clap-libs/clap/LICENSE" = "ced49f9ef950277afdb56199369ea6e8165ebfdbfbb37ebfe1827e0de892088d";
    "clap-libs/clap-helpers/LICENSE" = "ced49f9ef950277afdb56199369ea6e8165ebfdbfbb37ebfe1827e0de892088d";
  };
  lumenMIT = "24cc9e5f17004433769e56abfb437a907d134ac0d272cf272bde2920942e017e";
  baseviewApache = "95bd3988beee069fa2848f648dab43cc6e0b2add2ad6bcb17360caf749802bcc";
  baseviewMIT = "23f18e03dc49df91622fe2a76176497404e46ced8a715d9d2b67a7446571cca3";
in
{
  # amsynth's src is a tarball; installPhase stays in its unpacked source root.
  amsynth = from "." "" {
    COPYING = "1c36ae1e7b0f6cce4b4ffe969b71f83635734804acdd38544443564b00f8783a";
    "external/MTS-ESP/LICENSE" = mts;
  } + framework {
    "LICENSE.md" = "aca7d911fdc27bea07eadb18efb38225c3987d512816cea0cef203d1c96415e9";
    "modules/juce_graphics/image_formats/pnglib/LICENSE" = png;
    "modules/juce_graphics/image_formats/jpglib/README" = "4cf9c190f184019b61c36bcc49d4a24ffeb2a838c6f1690d6c4db14cfb2d0478";
  };
  lumen = lumena: project {
    LICENSE = lumenMIT;
    "Assets/Fonts/InterLicenseOFL.txt" = "262481e844521b326f5ecd053e59b98c8b2da78c8ee1bdbb6e8174305e54935a";
  } + from lumena "lumena/" { LICENSE = lumenMIT; } + juce8;
  # Dependency texts, not project licences.
  mechanodd = fxmeFX: from fxmeFX "FxmeFX/" {
    LICENSE = "bcd2b599189e804cac57af7f3ded8e78ed6a1a913d990b9ce75481ab5c2e3719";
  } + juce8;
  openkick = juce8;
  modal-synth = project {
    "LICENSES.md" = "2f9c41db7e915e9494ca8ab8a3d8b6a0c861e5f83039c9f38ec48a048b3919be";
    "libs/randutils/LICENSE.md" = "d8212ff19f29bf8ba6dd7147b529dd721b156adbf07be331c97d0d6bfe56ebd7";
    "libs/melatonin_inspector/LICENSE" = "d813cde81ac44702941b1e515eb2829c5f15575feb59c69d6a3def1b7035c411";
  } + juce8;
  neuralnote = project {
    LICENSE = "a45501830de8c64fdff83448c3bf104f2596ab9287aab51885f748eb65992ab1";
    "Installers/license.txt" = "bb43b221035d73b4f7bf920bc7faeef6a130f083de266dc82fe4c1baffb84958";
    "ThirdParty/RTNeural/LICENSE" = "6d9ac317a4deca634d0a6112002768c6c2a4c6a09fcb5058f1a5718b5570dedb";
  } + juce8;
  reevr = gpl + juce8 + lv2;
  ripplerx = gpl + project { "libs/MTS-ESP/LICENSE" = mts; } + juce8 + lv2;
  setekh = extensions: gpl + juce8 + lv2 + clap extensions;
  space-dust-synthesizer = gpl + project {
    "installer/THIRD-PARTY-NOTICES.txt" = "94a22f69ba7f1bc46fafe6c45338777bfe528d8f811daf41a103b13829f70d07";
  } + juce8;
  squelchbox = gpl + from "$cargoDeps" "cargo/" {
    "source-git-0/assert_no_alloc-1.1.2/LICENSE" = "dd500e3a5cbd69f023aa74fddd61803d7d45aad35f0b606cd40b13c1602f8d8b";
    "source-git-1/baseview-0.1.0/LICENSE-APACHE" = baseviewApache;
    "source-git-1/baseview-0.1.0/LICENSE-MIT" = baseviewMIT;
    "source-git-2/baseview-0.1.0/LICENSE-APACHE" = baseviewApache;
    "source-git-2/baseview-0.1.0/LICENSE-MIT" = baseviewMIT;
    "source-git-3/clap-sys-0.5.0/LICENSE-APACHE" = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30";
    "source-git-3/clap-sys-0.5.0/LICENSE-MIT" = "23f18e03dc49df91622fe2a76176497404e46ced8a715d9d2b67a7446571cca3";
    "source-git-4/egui-baseview-0.5.0/LICENSE" = "5d50785f7befa433666d0543ef7314653861a11ec1362ba1cf5ec57d444996fa";
    "source-git-5/nih_plug-0.0.0/LICENSE" = "7088dc1293488d86744ee81349fcc2fb6550345dcf4ad676b5984774e08fc1d7";
    "source-git-7/vst3-com-0.1.0/LICENSE" = "c2cfccb812fe482101a8f04597dfc5a9991a6b2748266c47ac91b6a5aae15383";
  };
  ultramaster-kr106 = gpl + project {
    THIRD_PARTY_LICENSES = "91bbebeb47b36d7c8cc25bf49ae44bbc4304b21eb87df85a6929332b1484abd7";
    "resources/fonts/OFL.txt" = "061859026d17edfe39918fb56c1a071cea40b9ad50a8f90418f05440618af25c";
  } + juce8 + lv2 + clap "$src/libs/clap-juce-extensions";
  vaporizer2 = extensions: project {
    LICENSE = "605e9047a563c5c8396ffb18232aa4304ec56586aee537c45064c6fb425e44ad";
    "VASTvaporizer/Source/muFFT/COPYING" = "524e4ac3e133679c008101bde0b63334f742bd383c70888a21cafa8b392ea7c6";
    "VASTvaporizer/Source/AnaMark-Tuning-Library/LICENSE.md" = "673928fa2ad25d629870f424bdf052b5ecea2c10a824e3ff85d27c90e87e4be9";
  } + juce8 + lv2 + clap extensions;
}
