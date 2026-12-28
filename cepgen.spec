### RPM external cepgen 1.4.0

Source: https://github.com/cepgen/cepgen/archive/refs/tags/%{realversion}.tar.gz
BuildRequires: cmake ninja
Requires: gsl OpenBLAS hepmc hepmc3 lhapdf pythia6 pythia8 root sherpa3 bz2lib zlib xz python3
# ROOT uses the json package, and seems to require that it be availble also when other packages use ROOT
Requires: json

%prep
%setup -n %{n}-%{realversion}
sed -i -e 's|cepgen_add_addon(BoostWrapper)||' addons/CMakeLists.txt
sed -i -e 's|LIBRARIES SHERPA::All|LIBRARIES SHERPA::All MPI::MPI_CXX|' addons/SherpaWrapper/CMakeLists.txt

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
export PYTHIA8_DIR=${PYTHIA8_ROOT}
export ROOTSYS=${ROOT_ROOT}
export SHERPA_DIR=${SHERPA3_ROOT}

cmake ../%{n}-%{realversion} \
  -G Ninja \
  -DCMAKE_INSTALL_PREFIX:PATH="%i" \
  -DCMAKE_BUILD_TYPE=%{cmake_build_type} \
  -DCMAKE_Fortran_COMPILER=$(which gfortran) \
  -DBoost_NO_SYSTEM_PATHS=ON \
  -DGSL_ROOT_DIR="${GSL_ROOT}" \
  -DGSL_CBLAS_LIBRARY="${OPENBLAS_ROOT}/lib/libopenblas.so" \
  -DSHERPA_INCLUDE="${SHERPA3_ROOT}/include/SHERPA-MC3" \
  -DCMAKE_PREFIX_PATH="%{cmake_prefix_path}"

ninja -v %{makeprocesses}

%install
cd ../build
ninja -v %{makeprocesses} install

case $(uname) in Darwin ) so=dylib ;; * ) so=so ;; esac
rm -f %i/lib/libCepGen*-[A-Z]*-%realversion.$so

%post
%{relocateConfig}bin/cepgen
