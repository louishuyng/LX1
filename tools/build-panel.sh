#!/bin/sh
# Blood #3631: a hidden panel can hold all its Metal drawables.
# Build only from the reviewed lock, never modify fetched packages in place.
set -eu
root=$PWD
blood=$1
out=$2
echo '4bba6922e0e621582255dfd4a5cf9131a79f8b3e9a67a023383f0575cebb61cb  package.lock' | shasum -a 256 -c -
"$blood" check --all-errors .
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/app" "$work/pkg"
cp -R src "$work/app/"
echo 'Workspace { members: ["app","pkg/**"], toolchain: "0.0.22" }' > "$work/workspace.blood"
# Workspace members resolve local dependencies instead of registry grants.
sed '/toolchain:/d;s/, source: .Blood//g;s/, allow_callbacks: \["blood_ui_live_relayout_cb"\]//' package.blood > "$work/app/package.blood"
awk -F'"' '/hash: "blake3:/{hash=substr($2,8)} /path: "pkg\//{print hash,$2}' package.lock |
while read -r hash path; do
    cp -R ".blood/pkgs/$hash" "$work/$path"
    chmod -R u+w "$work/$path"
done
cd "$work"
# Pin every byte and relative path, including native code and callback declarations.
test -z "$(find pkg ! -type d ! -type f -print)"
digest=$(find pkg -type f | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256)
if [ "${digest%% *}" != 63197ca88d4e5ffda1bdcd7e0dfbed517bd7d1d28fc73827939815d75eec3f57 ]; then
    echo "Blood package contents differ from the verified 0.0.22 sources" >&2
    exit 1
fi
git apply "$root/tools/blood-0.0.22.patch"
# Compile the app's panel decoration in the verified scratch copy only.
cp "$root/app/SplitGlow.m" pkg/ui/mac/SplitGlow.inc
"$blood" build muoi.main -o "$out"
