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
