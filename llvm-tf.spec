# Keep the source pin independent of TensorFlow-only recipe updates.
%define tf_version  2.21.0
%define tag         5356f6b5efa5ff5e38dd6b08ccafa0297bfbf3de
### RPM external llvm-tf %{tf_version}
BuildRequires: bazel java-env llvm
Requires: gcc python3 zlib zstd
## INCLUDE cpp-standard
## INCLUDE compilation_flags
## INCLUDE microarch_flags

%define branch cms/v%{realversion}-llvm-tf
%define build_type opt
%define keep_archives true
%define repo_cache %{cmsroot}/tensorflow-repository_cache
%if "%{cms_cxx_standard}" >= "20"
%undefine cms_cxx_standard
%define cms_cxx_standard 20
%endif

Source0: git+https://github.com/cms-externals/tensorflow.git?obj=%{branch}/%{tag}&export=tensorflow-%{realversion}&output=/tensorflow-%{realversion}.tgz

%prep
%setup -q -n tensorflow-%{realversion}
# LLVM/MLIR do not need TensorFlow's Python wheel dependencies.
tf_requirement=requirements_lock_%{cms_python3_major_version}_%{cms_python3_minor_version}.txt
test -f ${tf_requirement}
truncate -s 0 ${tf_requirement}

%build
export PYTHON_BIN_PATH="$(which python3)"
export USE_DEFAULT_PYTHON_LIB_PATH=1
export PYTHONPATH=${PYTHON3PATH}
export TF_PYTHON_VERSION=%{cms_python3_major_minor_version}
export GCC_HOST_COMPILER_PATH="$(which gcc)"
export TF_NEED_CLANG=1
export CLANG_COMPILER_PATH="${LLVM_ROOT}/bin/clang"
export CC_OPT_FLAGS="-Wno-sign-compare"
export TF_NEED_CUDA=0
export TF_NEED_ROCM=0
export TF_NEED_TENSORRT=0
export TF_NEED_MKL=0
export TF_ENABLE_XLA=1
export TF_SET_ANDROID_WORKSPACE=false
export TEST_TMPDIR=%{_builddir}/build
export TF_CMS_EXTERNALS=%{_builddir}/cms_externals.txt
echo "zlib:${ZLIB_ROOT}" > ${TF_CMS_EXTERNALS}
export TF_SYSTEM_LIBS=zlib

./configure

BAZEL_OPTS="--batch --output_user_root ../build"
if [ $(${JAVA_HOME}/bin/java -version 2>&1 | grep -E -i 'openjdk version "[1-9]' | sed -E 's|.* "([0-9]+)[.].*|\1|') -ge 17 ]; then
  BAZEL_OPTS="$BAZEL_OPTS --host_jvm_args=--add-opens=java.base/java.nio=ALL-UNNAMED"
  BAZEL_OPTS="$BAZEL_OPTS --host_jvm_args=--add-opens=java.base/java.lang=ALL-UNNAMED"
fi
BAZEL_OPTS="$BAZEL_OPTS build --verbose_failures --config=%{build_type} --config=clang_local --config=nogcp --config=nonccl"
BAZEL_OPTS="$BAZEL_OPTS --cxxopt=-std=c++%{cms_cxx_standard} --host_cxxopt=-std=c++%{cms_cxx_standard} --jobs %{compiling_processes}"
%if "%{selected_microarch}"
BAZEL_OPTS="$BAZEL_OPTS --copt=%{selected_microarch} --copt=-DEIGEN_USE_AVX512_GEMM_KERNELS=0"
%endif
%if "%{?arch_build_flags}"
BAZEL_OPTS="$BAZEL_OPTS $(echo %{arch_build_flags} | tr ' ' '\n' | grep -v '^$' | sed -e 's|^|--copt=|' | tr '\n' ' ')"
%endif
BAZEL_OPTS="$BAZEL_OPTS --repo_env=ML_WHEEL_TYPE=release --repository_cache=%{repo_cache}"
BAZEL_OPTS="$BAZEL_OPTS --@llvm-project//llvm:pfm=disable"
BAZEL_OPTS="$BAZEL_OPTS --host_action_env=LD_LIBRARY_PATH=${LD_LIBRARY_PATH} --action_env=LD_LIBRARY_PATH=${LD_LIBRARY_PATH}"

bazel $BAZEL_OPTS @llvm-project//llvm:all @llvm-project//mlir:all

%install
build_dir=$(readlink bazel-out | sed 's|/execroot/org_tensorflow/bazel-out$||')
llvm_repo=${build_dir}/external/llvm-project
for project in llvm mlir; do
  mkdir -p %{i}/include %{i}/lib/${project} %{i}/bin
  cp -rL ${llvm_repo}/${project}/include/. %{i}/include/
  cp -rL bazel-bin/external/llvm-project/${project}/include/. %{i}/include/
  # XLA's SPIR-V backend also includes LLVM target-private headers.
  mkdir -p %{i}/include/${project}/lib
  for headers in ${llvm_repo}/${project}/lib bazel-bin/external/llvm-project/${project}/lib; do
    if [ -d "${headers}" ]; then
      (cd "${headers}"; find . -type f \( -name '*.h' -o -name '*.inc' -o -name '*.def' -o -name '*.td' \) \
        -exec cp --parents -p '{}' %{i}/include/${project}/lib/ \;)
    fi
  done
  # Keep archive names in separate namespaces, matching the Bazel packages.
  find bazel-bin/external/llvm-project/${project} -maxdepth 1 -type f \
    \( -name 'lib*.a' -o -name 'lib*.lo' \) -exec cp -p '{}' %{i}/lib/${project}/ \;
  find bazel-bin/external/llvm-project/${project} -maxdepth 1 -type f \
    -executable ! -name '*.so*' ! -name '*.a' ! -name '*.o' -exec sh -ec '
      destination=$1
      shift
      for binary do
        if [ "$(head -c 4 "$binary")" = "$(printf "\177ELF")" ]; then
          install -m 0755 "$binary" "$destination"
        fi
      done
    ' sh %{i}/bin/ '{}' +
done
test -s %{i}/lib/llvm/libSupport.a
test -s %{i}/lib/mlir/libIR.a
test -x %{i}/bin/llvm-tblgen
test -x %{i}/bin/mlir-tblgen
python3 third_party/cms/llvm_prebuilt.py export %{i} ${llvm_repo}
