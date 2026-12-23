## INCLUDE rocm/hipblaslt-common
### RPM external hipblaslt %{rocm_version_num}
# return a status from hipblasLtCreate and hipblasLtDestroy instead of calling exit(), reduced backport of
# https://github.com/ROCm/rocm-libraries/pull/17650; remove when updating to a ROCm version that includes it
Patch1: patches/hipblaslt-create-return-status
%define ROCMPostPrep patch -p3 -i %{PATCH0}; patch -p3 -i %{PATCH1}
## INCLUDE rocm/libraries-build
