# Exact upstream and patch pins.
selector:
let
  tract = ./tract;
  oiko = ./oiko;
  checked = path: digest:
    assert builtins.readFileType path == "regular" && builtins.hashFile "sha256" path == digest;
    path;
  spec = if selector == "tract" then {
    family = "tract";
    recipe = tract + "/windows.nix";
    pin = (builtins.fromJSON (builtins.readFile (tract + "/source.json"))) // { version = "0.2.0"; };
    gitHashes = builtins.fromJSON (builtins.readFile (tract + "/locked-git.json"));
    framework = [
      (checked (tract + "/windows-teardown.patch") "c775851792d298565b1822b69460287536a0df99a8c208155caf9b04e34fa2e2")
      (checked (tract + "/windows-clap-visibility-framework.patch") "df509b88dd02667cda9533f3430afe431f24c7ee6d3c1ceb1681d33160411e38")
    ];
    patches = [
      (checked (tract + "/windows-clap-visibility-editor.patch") "95cf0ff8db08829cc6db6c1aedd66b3bc571fa99412a787cd39eca32a08ab5f7")
      (checked (tract + "/windows-multosis-stack.patch") "4d6e3bd568ffddc1c9a8c70e0363aee1744cbeb4b4e381d8c3108f43a3700120")
    ];
  } else if selector == "oiko" then {
    family = "oiko";
    recipe = oiko + "/windows.nix";
    pin = {
      version = "0.5.1";
      rev = "125c246ca2fee15cf3576bf21a27f31cf415e632";
      sha256 = "34874a6f1399884c27944bf1ab2eb617479c1973a0119f79500eaa9c1038b9b0";
      lockSha256 = "74d355e8a1e00c5588f2d881b363f347ae85ba33c692902ea48563af48c9b556";
    };
    gitHashes = {};
    framework = [];
    patches = [ (checked (oiko + "/windows-teardown.patch") "14da4a3d95e7af876b02062830269a9a415210498ad919ff7b98052cae4da63e") ];
  } else throw "Windows HOLD: unsupported Rust variant";
in spec // {
  patchDigests = map (path: { name = baseNameOf path; sha256 = builtins.hashFile "sha256" path; })
    (spec.framework ++ spec.patches);
}
