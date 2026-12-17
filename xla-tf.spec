## INCLUDE tensorflow/version
### RPM external xla-tf %{tf_version}
BuildRequires: tensorflow-llvm
BuildRequires: eigen hwloc sqlite grpc py3-pybind11 flatbuffers curl py3-numpy
%define enable_gpu 0
%define keep_archives true
## INCLUDE tensorflow/build
