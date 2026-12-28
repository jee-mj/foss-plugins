{ lib, stdenvNoCC, gccStdenv, fetchurl, autoPatchelfHook, python3, cudaPackages_12_9, patchelf, zlib
, provider ? "cpu"
}:
assert builtins.elem provider [ "cpu" "cuda" ];
let
  # The pinned official GPU archive is documented as CUDA 12. Exact archive
  # SONAME inspection is mandatory before any later build/load qualification.
  cudaPackages = cudaPackages_12_9;
  version = "1.24.4";
  archiveName = "onnxruntime-linux-x64${lib.optionalString (provider == "cuda") "-gpu"}-${version}";
in
assert lib.assertMsg (provider != "cuda" || lib.versions.major cudaPackages.cuda_cudart.version == "12")
  "AudioRestorationVST CUDA archive requires a CUDA 12 package set";
stdenvNoCC.mkDerivation {
  pname = "audio-restoration-onnxruntime-${provider}-bin";
  inherit version;
  src = fetchurl {
    url = "https://github.com/microsoft/onnxruntime/releases/download/v${version}/${archiveName}.tgz";
    hash = if provider == "cpu" then "sha256-OiEfvqJSweZikGWPG3NbdyBWFJ8oMh5xwwiULNtUt0c="
      else "sha256-xfgE/10jm0NvpZ6fL7KIo59+uVUvamNsi3HnkukaiAg=";
  };
  nativeBuildInputs = [ autoPatchelfHook python3 ] ++ lib.optional (provider == "cuda") patchelf;
  buildInputs = [ gccStdenv.cc.cc.lib zlib ] ++ lib.optionals (provider == "cuda") (with cudaPackages; [
    cuda_cudart libcublas libcufft libcurand cudnn libnvjitlink
  ]);
  preUnpack = ''
    python3 ${./audit-archive.py} "$src" > archive-members.txt
  '';
  dontConfigure = true;
  dontBuild = true;
  installPhase = ''
    runHook preInstall
    mkdir -p "$out/lib" "$out/include/onnxruntime" "$out/share/doc/$pname"
    cp -r include/. "$out/include/onnxruntime/"
    cp -a lib/libonnxruntime.so* lib/libonnxruntime_providers_shared.so "$out/lib/"
    ${lib.optionalString (provider == "cuda") ''
      # Fail closed on archive ABI mismatch; no CUDA 13 substitutions or SONAME rewriting.
      needed=$(patchelf --print-needed lib/libonnxruntime_providers_cuda.so)
      printf '%s\n' "$needed" | grep -Fxq 'libcudart.so.12'
      test "$(printf '%s\n' "$needed" | grep -E '^libcudart\.so(\.|$)')" = 'libcudart.so.12'
      cp lib/libonnxruntime_providers_cuda.so "$out/lib/"
    ''}
    # TensorRT is not the selected provider and must not acquire its closure.
    cp LICENSE ThirdPartyNotices.txt VERSION_NUMBER GIT_COMMIT_ID "$out/share/doc/$pname/"
    cp ../archive-members.txt "$out/share/doc/$pname/"
    runHook postInstall
  '';
  passthru = {
    inherit provider;
    cudaCudartVersion = if provider == "cuda" then cudaPackages.cuda_cudart.version else null;
    provenance = "official-model-free-binary";
    sourceRevision = "2d924974ef147392ced8409d36bd6d2e7fcc8a74";
    archiveAuditScript = ./audit-archive.py;
  };
  meta = {
    description = "Official model-free ONNX Runtime binary and headers for AudioRestorationVST";
    homepage = "https://github.com/microsoft/onnxruntime";
    license = lib.licenses.mit;
    platforms = [ "x86_64-linux" ];
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
  };
}
