# OMP Plugin Template

A native [Oh My Pi](https://github.com/can1357/oh-my-pi) plugin with a thin TypeScript extension and a dependency-free Rust companion. The example counts words and lines. It exposes the same Rust operation to a human slash command and an agent tool.

## Run it

Use GitHub’s **Use this template** button to start your plugin, or try this one first. Requires OMP and a Rust toolchain. The integration check pins OMP 19.7.0; no separate Bun or Node install is needed.

```sh
git clone https://github.com/ethereumdegen/omp-plugin-template.git
cd omp-plugin-template
cargo install --path . --locked
omp plugin link .
omp
```

If `cargo install` succeeded but OMP cannot find the companion, put Cargo’s binary directory (normally `~/.cargo/bin`) on `PATH` before starting OMP. Install and link are separate on purpose: loading the plugin never builds or downloads executable code.

- Run `/template-text-stats café and tea` in OMP to see `Words: 3` and `Lines: 1` without making a model call.
- Ask the agent to call `template_text_stats` with literal text to exercise the same operation as an agent tool.
- Remove the OMP link with `omp plugin uninstall omp-plugin-template`.

## Make it yours

1. Rename the package in `package.json`, the binary in `Cargo.toml` and `Cargo.lock`, and the tool/command names in `src/index.ts`. Update the tests to match.
2. Put computation in `src/main.rs`. Use UTF-8 stdin for inputs, stdout for successful results, and stderr plus a nonzero exit status for errors. The extension uses a fixed executable, not a shell string.
3. Use `src/index.ts` for OMP registration, approvals, cancellation, and user-facing output. The `omp.extensions` manifest is what makes OMP load the extension. For more hooks and commands, see the [OMP extension authoring guide](https://github.com/can1357/oh-my-pi/blob/main/docs/skills/authoring-extensions.md).
4. For distribution, decide how to deliver the companion binary independently of the JS package. This template builds it from source; it does not install a binary through a package script.

## Verify

```sh
cargo fmt --check
cargo test --locked
cargo build --locked
python3 tests/smoke.py
```

The smoke test links the plugin into a temporary OMP home and checks the slash command’s output through OMP RPC. It does not use a model or change your normal OMP profile.
