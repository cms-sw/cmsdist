## INCLUDE tensorflow/version
### RPM external tensorflow-llvm %{tf_version}
Requires: python3 zlib zstd
%define enable_gpu 0
%define tf_repo_cache_prefix %{n}
%define build_targets @llvm-project//llvm:all @llvm-project//mlir:all
## INCLUDE tensorflow/build
