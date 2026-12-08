## INCLUDE tensorflow/version
### RPM external tensorflow-xla-runtime %{tf_version}
## INCLUDE cpp-standard
## INCLUDE compilation_flags
## INCLUDE microarch_flags

Source99: scram-tools.file/tools/eigen/env
Patch0: patches/tensorflow-xla-runtime-absl
Requires: eigen abseil-cpp tensorflow
BuildRequires: cmake

%prep
case ${TENSORFLOW_VERSION} in
  %{realversion}|%{realversion}-*) ;;
  * ) echo "ERROR: Mismatch %{n} (%{realversion}) and tensorflow (${TENSORFLOW_VERSION}) versions."
      echo "Please update %{n}.spec to use ${TENSORFLOW_VERSION} verison."
      exit 1
      ;;
esac

rsync -a --no-o --no-g ${TENSORFLOW_ROOT}/xla-aot-runtime/ ./xla-aot-runtime/
%patch0 -p1

%build
source %{_sourcedir}/env
export CPATH="${CPATH}:${EIGEN_ROOT}/include/eigen3"

CXXFLAGS="-fPIC -Wl,-z,defs -DEIGEN_USE_AVX512_GEMM_KERNELS=0 %{arch_build_flags} ${CMS_EIGEN_CXX_FLAGS} %{selected_microarch}"

pushd xla-aot-runtime/src
  # remove unnecessary implementations that use symbols that are not even existing
  find . -type f -path '*/service/cpu/runtime_fork_join.cc' | xargs rm -f

  cmake . \
    -DCMAKE_CXX_FLAGS="${CXXFLAGS} -I${TENSORFLOW_ROOT}/include" \
    -DCMAKE_BUILD_TYPE=%{cmake_build_type} \
    -DCMAKE_CXX_STANDARD=%{cms_cxx_standard} \
    -DCMAKE_PREFIX_PATH=${ABSEIL_CPP_ROOT} \
    -DCMAKE_SHARED_LINKER_FLAGS="-L../lib -Wl,--whole-archive -l:libfft_wrapper.pic.a -Wl,--no-whole-archive -l:libfft.pic.a" \
    -DBUILD_SHARED_LIBS=ON
  make %{makeprocesses} VERBOSE=1
popd

%install

mkdir -p %{i}/lib
mv xla-aot-runtime/src/libtf_xla_runtime.so %{i}/lib/
