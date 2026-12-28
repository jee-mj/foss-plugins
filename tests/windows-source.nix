let
  interface = import ../pkgs/windows-source;
  off = interface { pkgs = throw "disabled interface forced package set"; };
  unapproved = builtins.tryEval (builtins.deepSeq (interface {
    pkgs.config.allowUnfree = false; enable = true; selector = "oiko";
  }) true);
  unsupported = builtins.tryEval (builtins.deepSeq (interface {
    pkgs.config.allowUnfree = true; enable = true; authorizeLocalInputs = true; selector = "gunk";
  }) true);
  held = builtins.tryEval (builtins.deepSeq (interface {
    pkgs.config.allowUnfree = true; enable = true; authorizeLocalInputs = true; selector = "tract";
  }) true);
in assert off == {}; assert !unapproved.success; assert !unsupported.success; assert !held.success; true
