## INCLUDE tensorflow/compiler-version
### RPM external xla-tf %{tf_version}
BuildRequires: tensorflow-llvm eigen hwloc sqlite grpc py3-pybind11 flatbuffers curl
Requires: tensorflow-llvm
%define use_llvm_tf 0
## INCLUDE tensorflow/compiler-package

# The unified TensorFlow recipes call the LLVM package tensorflow-llvm.
export LLVM_TF_ROOT=${TENSORFLOW_LLVM_ROOT:?tensorflow-llvm build dependency is required}

# Supply the CMS libraries and gRPC code generation tools used by XLA.
echo "eigen_archive:${EIGEN_ROOT}" >> ${TF_CMS_EXTERNALS}
echo "hwloc:${HWLOC_ROOT}" >> ${TF_CMS_EXTERNALS}
echo "org_sqlite:${SQLITE_ROOT}" >> ${TF_CMS_EXTERNALS}
echo "com_github_grpc_grpc:${GRPC_ROOT}" >> ${TF_CMS_EXTERNALS}
echo "pybind11:${PY3_PYBIND11_ROOT}" >> ${TF_CMS_EXTERNALS}
echo "flatbuffers:${FLATBUFFERS_ROOT}" >> ${TF_CMS_EXTERNALS}
echo "curl:${CURL_ROOT}" >> ${TF_CMS_EXTERNALS}
# Match the wheel's system OpenSSL mapping; bundled BoringSSL exposes a
# different EVP API and cannot be mixed with the consumer's -lcrypto.
echo "boringssl:" >> ${TF_CMS_EXTERNALS}
export TF_SYSTEM_LIBS=zlib,eigen_archive,hwloc,org_sqlite,com_github_grpc_grpc,pybind11,flatbuffers,curl,boringssl
test -x "${GRPC_ROOT}/bin/grpc_cpp_plugin"
export PATH="${GRPC_ROOT}/bin:${PATH}"
./configure

# Match the TensorFlow wheel's Clang 23 workaround for Highway dispatch in
# XLA packing while keeping the x86-64-v2 baseline for this producer.
BAZEL_OPTS="$BAZEL_OPTS --per_file_copt=external/jpegxl/.*,external/com_google_highway/.*,external/highway/.*,external/xla/xla/packing[.]cc@-DHWY_COMPILE_ONLY_STATIC=1"
BAZEL_OPTS="$BAZEL_OPTS --host_per_file_copt=external/jpegxl/.*,external/com_google_highway/.*,external/highway/.*,external/xla/xla/packing[.]cc@-DHWY_COMPILE_ONLY_STATIC=1"
# Clang 23 can spend excessive time compiling XNNPACK's AVX-512 unary kernel.
%ifarch x86_64
BAZEL_OPTS="$BAZEL_OPTS --per_file_copt=external/XNNPACK/ynnpack/kernels/unary/x86_avx512[.]cc@-mtune=generic"
BAZEL_OPTS="$BAZEL_OPTS --host_per_file_copt=external/XNNPACK/ynnpack/kernels/unary/x86_avx512[.]cc@-mtune=generic"
%endif
BAZEL_OPTS="$BAZEL_OPTS --define=with_numa_support=true"
# Match tensorflow-sources' default contraction/MKL configuration before querying.
%if "%{?enable_tf_mkldnn:set}" != "set"
%define enable_tf_mkldnn 0
%endif
%if "%{enable_tf_mkldnn}" == "0"
BAZEL_OPTS="$BAZEL_OPTS --define=zendnn=true --define=build_with_mkl_dnn_only=false --define=build_with_mkl=false --define=enable_mkl=false --define=tensorflow_mkldnn_contraction_kernel=0 --define=build_with_mkl_opensource=false"
%endif

xla_tf_targets=%{_builddir}/xla-tf-targets.txt
bazel $(echo "$BAZEL_OPTS" | sed -e 's| build | cquery |') \
  'filter("^@+(xla//xla|tsl//tsl)(:|/)", deps(//tensorflow/tools/pip_package:wheel))' \
  --output=label | cut -d' ' -f1 | grep -E '^@+(xla//xla|tsl//tsl)(:|/)' | sort -u > "$xla_tf_targets"
test -s "$xla_tf_targets"
xla_tf_build_targets=$(tr '\n' ' ' < "$xla_tf_targets")
bazel $BAZEL_OPTS $xla_tf_build_targets

%install
mkdir -p %{i}/include %{i}/lib %{i}/share/xla-tf
for source in third_party/xla/xla third_party/xla/third_party/tsl/tsl; do
  (cd "$(dirname "${source}")"; find "$(basename "${source}")" -type f \
    \( -name '*.h' -o -name '*.inc' -o -name '*.def' \) \
    -exec cp --parents -p '{}' %{i}/include/ \;)
done
for repository in xla tsl; do
  generated=bazel-bin/external/${repository}
  if [ -d "${generated}" ]; then
    (cd "${generated}"; find . -type f \
      \( -name '*.h' -o -name '*.inc' -o -name '*.def' \) \
      -exec cp --parents -p '{}' %{i}/include/ \;)
    (cd "${generated}"; find . -type f \
      \( -name 'lib*.a' -o -name 'lib*.lo' \) \
      -exec cp --parents -p '{}' %{i}/lib/ \;)
  fi
done
test -s %{i}/lib/xla/hlo/ir/libhlo.pic.a
# Bazel uses .lo for alwayslink libraries such as the CPU compiler registrar.
test -s %{i}/lib/xla/service/cpu/libcpu_compiler.pic.a || \
  test -s %{i}/lib/xla/service/cpu/libcpu_compiler.pic.lo
find %{i}/lib -type f \( -name '*.a' -o -name '*.lo' \) | sort > %{i}/share/xla-tf/archives.txt
echo "%{tag}" > %{i}/share/xla-tf/tensorflow-source-commit.txt
