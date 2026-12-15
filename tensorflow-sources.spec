## INCLUDE tensorflow/version
### RPM external tensorflow-sources %{tf_version}
%define tf_repo_cache_prefix tensorflow
%define build_targets //tensorflow/tools/pip_package:wheel
BuildRequires: tensorflow-llvm
## INCLUDE cpp-standard
## INCLUDE tensorflow/tensorflow-requires
## INCLUDE tensorflow/build
