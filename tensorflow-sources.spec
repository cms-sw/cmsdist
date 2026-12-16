## INCLUDE tensorflow/version
# Consumer-only adapter changes; retain the LLVM/XLA producer source pins.
%define branch cms/v%{realversion}-xla-tf
%define tag 2751ef3892142ca099c92e7167f1f5e6c5873a81
### RPM external tensorflow-sources %{tf_version}
%define tf_repo_cache_prefix tensorflow
%define build_targets //tensorflow/tools/pip_package:wheel
BuildRequires: tensorflow-llvm xla-tf
## INCLUDE cpp-standard
## INCLUDE tensorflow/tensorflow-requires
## INCLUDE tensorflow/build
## INCLUDE tensorflow/install
