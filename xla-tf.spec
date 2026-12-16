## INCLUDE tensorflow/version
### RPM external xla-tf %{tf_version}
BuildRequires: tensorflow-llvm eigen hwloc sqlite grpc py3-pybind11 flatbuffers curl
Requires: gcc python3 zlib zstd tensorflow-llvm
%define enable_gpu 0
%define keep_archives true
%define tf_repo_cache_prefix tensorflow
## INCLUDE system_microarch
%if "%{system_microarch}"
%define override_microarch_name %{system_microarch_name}
%define override_microarch %{system_microarch}
%endif
## INCLUDE tensorflow/build
## INCLUDE tensorflow/install
