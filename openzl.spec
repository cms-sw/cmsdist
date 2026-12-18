### RPM external openzl 0.3.0
## INITENV +PATH PYTHON3PATH %i/${PYTHON3_LIB_SITE_PACKAGES}

Source: https://github.com/meta/openzl/archive/refs/tags/v%{realversion}.tar.gz
Patch0: patches/openzl-external-deps
Patch1: patches/openzl-cli-python
BuildRequires: cmake gmake py3-nanobind
Requires: zstd lz4 python3

%prep
%setup -n %{n}-%{realversion}
%patch0 -p1
%patch1 -p1
rm -fr tools/training/tests

%build
export PYTHONPATH=${PYTHON3PATH}
cmake -S . -B build \
  -DCMAKE_BUILD_TYPE=%{cmake_build_type} \
  -DCMAKE_INSTALL_PREFIX=%{i} \
  -DCMAKE_INSTALL_LIBDIR=lib \
  -DCMAKE_PREFIX_PATH="%{cmake_prefix_path}" \
  -DBUILD_SHARED_LIBS=OFF \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
  -DPython_EXECUTABLE="${PYTHON3_ROOT}/bin/python3" \
  -Dnanobind_DIR="$("${PYTHON3_ROOT}/bin/python3" -m nanobind --cmake_dir)" \
  -DOPENZL_BUILD_SHARED_LIBS=ON \
  -DOPENZL_INSTALL=ON \
  -DOPENZL_CPP_INSTALL=ON \
  -DOPENZL_BUILD_CPP=ON \
  -DOPENZL_BUILD_ALL=OFF \
  -DOPENZL_BUILD_TESTS=OFF \
  -DOPENZL_BUILD_BENCHMARKS=OFF \
  -DOPENZL_BUILD_EXAMPLES=OFF \
  -DOPENZL_BUILD_CLI=ON \
  -DOPENZL_BUILD_TOOLS=OFF \
  -DOPENZL_BUILD_CUSTOM_PARSERS=ON \
  -DOPENZL_BUILD_PYTHON_EXT=ON \
  -DOPENZL_BUILD_PYTHON_EXT_TESTS=OFF \
  -DOPENZL_BUILD_PYTHON_DEMO=OFF \
  -DOPENZL_BUILD_PARQUET_TOOLS=OFF \
  -DOPENZL_BUILD_WASM=OFF \
  -DFETCHCONTENT_FULLY_DISCONNECTED=ON
# Keep internal CLI/Python support archives static; install only public outputs.
make -C build %{makeprocesses} VERBOSE=1 openzl openzl_cpp zli ext

%install
cmake --install build
