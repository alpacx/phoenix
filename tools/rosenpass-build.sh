#!/bin/sh
# Build the pinned upstream Rosenpass release as a static binary for the
# Linux bundle: platforms/linux/rust/target/rosenpass/rosenpass.
# Source: tag v0.2.3, commit checked below; Cargo.lock used as released.
set -eu
root="${PHOENIX_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
image=phoenix-rosenpass-build:local
tag=v0.2.3
commit=512fe426be9281366d92a910d391fe8ddd72bd10
out="$root/platforms/linux/rust/target/rosenpass"
if ! docker image inspect "$image" >/dev/null 2>&1; then
    docker build -q -t "$image" -f "$root/platforms/linux/rosenpass/Dockerfile.build" "$root/platforms/linux/rosenpass" >/dev/null
fi
mkdir -p "$out"
docker run --rm -v "$out":/out -v phoenix-rosenpass-cargo:/root/.cargo/registry \
    -v phoenix-rosenpass-src:/src "$image" sh -euc "
    if [ ! -d rosenpass/.git ]; then git clone --quiet --depth 1 --branch $tag https://github.com/rosenpass/rosenpass.git rosenpass; fi
    cd rosenpass
    test \"\$(git rev-parse HEAD)\" = $commit
    # Explicit --target: crt-static applies to the daemon only, build
    # scripts stay dynamic (bindgen loads libclang at run time).
    export SODIUM_USE_PKG_CONFIG=1 PKG_CONFIG_ALL_STATIC=1
    target=\$(rustc -vV | sed -n 's/^host: //p')
    export RUSTFLAGS='-C target-feature=+crt-static' CARGO_PROFILE_RELEASE_STRIP=symbols
    cargo build --quiet --release --locked --target \$target -p rosenpass --bin rosenpass
    file target/\$target/release/rosenpass | grep -q 'static'
    install -m 0755 target/\$target/release/rosenpass /out/rosenpass
    git rev-parse HEAD > /out/COMMIT
"
file "$out/rosenpass" 2>/dev/null || true
echo "Rosenpass $tag: $(wc -c < "$out/rosenpass" | tr -d ' ') bytes in $out"
