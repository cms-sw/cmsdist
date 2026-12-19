### RPM external cepgen 1.3.1

Source: https://github.com/cepgen/cepgen/archive/refs/tags/%{realversion}.tar.gz
Patch0: cepgen-python315
BuildRequires: cmake ninja
Requires: gsl OpenBLAS hepmc hepmc3 lhapdf pythia6 root bz2lib zlib xz python3
# ROOT uses the json package, and seems to require that it be availble also when other packages use ROOT
Requires: json

%prep
%setup -n %{n}-%{realversion}
%patch0 -p1

%build
rm -rf ../build
mkdir ../build
cd ../build

export GSL_DIR=${GSL_ROOT}
export OPENBLAS_DIR=${OPENBLAS_ROOT}
export HEPMC_DIR=${HEPMC_ROOT}
export HEPMC3_DIR=${HEPMC3_ROOT}
export LHAPDF_PATH=${LHAPDF_ROOT}
export PYTHIA6_DIR=${PYTHIA6_ROOT}
export ROOTSYS=${ROOT_ROOT}

cmake ../%{n}-%{realversion} \
  -G Ninja \
  -DCMAKE_INSTALL_PREFIX:PATH="%i" \
  -DCMAKE_BUILD_TYPE=%{cmake_build_type} \
  -DBoost_NO_SYSTEM_PATHS=ON \
  -DGSL_CBLAS_LIBRARY=${OPENBLAS_ROOT}/lib/libopenblas.so \
  -DCMAKE_CXX_FLAGS="-I${GSL_ROOT}/include" \
  -DCMAKE_PREFIX_PATH="%{cmake_prefix_path}"

ninja -v %{makeprocesses}

%install
cd ../build
ninja -v %{makeprocesses} install

case $(uname) in Darwin ) so=dylib ;; * ) so=so ;; esac
rm -f %i/lib/libCepGen*-[A-Z]*-%realversion.$so

%post
%{relocateConfig}bin/cepgen
