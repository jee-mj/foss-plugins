# No caller-provided approvals. An independent review must pin the specific
# recipe, selections and decision record here before even inspecting local
# inputs. Keep evidence and restricted material outside the source tree.
{ name, recipe, selection ? {}, trees ? {}, files ? {} }:
let
  decisions = {};
  decision = decisions.${name} or (throw "${name} HOLD: no independent source and asset clearance");
  regular = path:
    assert builtins.isPath path && builtins.readFileType path == "regular";
    builtins.hashFile "sha256" path;
  inventory = dir:
    assert builtins.isPath dir && builtins.readFileType dir == "directory";
    builtins.mapAttrs (leaf: type:
      let path = dir + "/${leaf}"; in
      if type == "directory" then inventory path
      else if type == "regular" then regular path
      else throw "${name} HOLD: link or special file"
    ) (builtins.readDir dir);
in
assert builtins.match "[0-9a-f]{64}" decision.evidenceSha256 != null;
assert builtins.match "0+" decision.evidenceSha256 == null;
assert decision.recipeSha256 == regular recipe;
assert decision.selection == selection;
assert decision.files == builtins.mapAttrs (_: regular) files;
assert decision.trees == builtins.mapAttrs (_: inventory) trees;
true