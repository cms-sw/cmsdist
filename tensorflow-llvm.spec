## INCLUDE tensorflow/version
### RPM external tensorflow-llvm %{tf_version}
Requires: python3 zlib zstd
%define enable_gpu 0
%define tf_repo_cache_prefix %{n}
# tensorflow/build queries the wheel graph and builds its LLVM/MLIR target list.
## INCLUDE tensorflow/build
## INCLUDE tensorflow/install
