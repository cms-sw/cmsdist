## INCLUDE rocm/flags
### RPM external libhipcxx %{rocm_version_num}
%define rocm_project hipccl/hipccl3/libhipcxx
# Header-only installation; GPU compilation is needed only by upstream tests.
%define cmake_args -Dlibhipcxx_ENABLE_INSTALL_RULES=ON -Dlibhipcxx_ENABLE_CMAKE_TESTS=OFF -Dlibhipcxx_ENABLE_CODEGEN=OFF -DLIBCUDACXX_ENABLE_LIBCUDACXX_TESTS=OFF -DLIBCUDACXX_ENABLE_HIP=OFF -DLIBCUDACXX_ENABLE_CUDA=OFF -DBUILD_TESTING=OFF -DCMAKE_INSTALL_LIBDIR=lib
## INCLUDE rocm/libraries-build
