## INCLUDE tensorflow/version
### RPM external xla-tf %{tf_version}
BuildRequires: tensorflow-llvm eigen hwloc sqlite grpc py3-pybind11 flatbuffers curl
Requires: gcc python3 zlib zstd tensorflow-llvm
%define enable_gpu 0
%define keep_archives true
%define tf_repo_cache_prefix tensorflow
%ifarch x86_64
%define override_microarch_name x86-64-v2
%define override_microarch -march=x86-64-v2
%endif
## INCLUDE tensorflow/build
