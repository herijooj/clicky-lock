{
  description = "Clicky Lock - Lock/unlock your computer with Bluetooth clicker buttons";
  inputs.nixpkgs.url = "github:nixos/nixpkgs/nixos-25.11";
  outputs = {self, nixpkgs, ...}: let
    pkgs = nixpkgs.legacyPackages.x86_64-linux;
  in {
    packages.x86_64-linux.default = pkgs.python3Packages.buildPythonApplication rec {
      pname = "clicky-lock";
      version = "1.0.0";
      src = ./.;
      
      propagatedBuildInputs = with pkgs.python3Packages; [
        evdev
        pyyaml
      ];
      
      nativeBuildInputs = with pkgs.python3Packages; [
        setuptools
        wheel
      ];
      
      pyproject = true;
      
      postInstall = ''
        mkdir -p $out/share/clicky-lock
        cp config/click-lock.yaml.example $out/share/clicky-lock/
        cp systemd/click-lock.service $out/share/clicky-lock/
        mkdir -p $out/share/clicky-lock/sounds
        cp sounds/*.mp3 $out/share/clicky-lock/sounds/ 2>/dev/null || true
      '';
      
      meta = with pkgs.lib; {
        description = "Lock/unlock your computer with Bluetooth clicker buttons";
        homepage = "https://github.com/herijooj/clicky-lock";
        license = licenses.mit;
        maintainers = ["herijooj"];
        platforms = platforms.linux;
      };
    };
  };
}
