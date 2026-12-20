# libvtium documentation

[Browse the guide and Rust reference](https://vtium.github.io/libvtium-docs/) · [Console documentation](https://vtium.github.io/vtium/) · [Qt example](https://github.com/vtium/vtium-qt)

This repository builds the library site. The [vtium workspace](https://github.com/vtium/vtium) owns the Rust crates, the guide and its examples. The [revision](revision) file selects the exact commit to read. The site shows that commit and links each documented item to its source through rustdoc. This development reference can be ahead of the console release.

## Build a local copy

Install Git, rustup, Python 3.12 or later and a C linker. The source checkout selects its own Rust toolchain.

```sh
python3 -m venv target/venv
. target/venv/bin/activate
python3 -m pip install --require-hashes -r requirements.txt
./build
python3 -m http.server --bind 127.0.0.1 --directory target/site 8020
```

Open [the local guide](http://127.0.0.1:8020/). To use a local Git repository that already contains the selected commit, run `./build ../vtium`. Both commands check out a clean copy of that commit in a temporary directory.

## Update the reference

Choose a reviewed commit in vtium/vtium. Put its full Git object ID in `revision`, run `./build`, and review the guide, crate links and source views together. Check whether the Qt example still uses the same API. Update its link if necessary.

Pull requests build the site and run the guide's Rust examples. A push to main builds and publishes the same output through GitHub Pages. A failed build leaves the previous deployment in place. Internal links use relative paths so that the site can move under a different base path.

The [MIT license](LICENSE) covers the site builder. Each build includes the library's own LICENSE and COPYING files.
