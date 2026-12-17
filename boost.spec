### RPM external boost 1.93.0
## INCLUDE compilation_flags
%define boost_tag %(echo %{realversion} | tr '.' '_')
Source: https://archives.boost.io/release/%{realversion}/source/boost_%{boost_tag}.tar.gz
Source1: boost_modulemap
Patch0: patches/boost-cms-fixes
Requires: python3 bz2lib zlib openmpi xz zstd


%prep
%setup -n %{n}_%{boost_tag}
%patch0 -p1

%build

%ifos darwin
  TOOLSET=darwin
%else
  TOOLSET=gcc
%endif

%if "%{?arch_build_flags}"
echo 'using gcc : : : <cxxflags>"%{arch_build_flags}" <cflags>"%{arch_build_flags}" ;' > user-config.jam
%endif

pushd tools/build
  sh bootstrap.sh ${TOOLSET}
  mkdir ./tmp-boost-build
  ./b2 install --prefix=./tmp-boost-build
  export PATH=${PWD}/tmp-boost-build/bin:${PATH}
popd

PYTHONV3=$(echo $PYTHON3_VERSION | cut -f1,2 -d.)

# enable boost::mpi
echo "using mpi ;" >> user-config.jam
echo "using python : ${PYTHONV3} : ${PYTHON3_ROOT}/bin/python3 : ${PYTHON3_ROOT}/include/python${PYTHONV3} : ${PYTHON3_ROOT}/lib ;" >> user-config.jam

# enable boost::iostreams Zstandard support
echo "using zstd : : <include>${ZSTD_ROOT}/include <search>${ZSTD_ROOT}/lib <name>zstd ;" >> user-config.jam

b2 -q \
   -d2 \
   define=BOOST_FILESYSTEM_DISABLE_STATX \
   %{makeprocesses} \
   --build-dir=build-boost \
   --disable-icu \
   --without-atomic \
   --without-container \
   --without-context \
   --without-coroutine \
   --without-exception \
   --without-graph \
   --without-graph_parallel \
   --without-locale \
   --without-log \
   --without-math \
   --without-random \
   --without-wave \
   --user-config=${PWD}/user-config.jam \
   toolset=${TOOLSET} \
   link=shared \
   threading=multi \
   variant=release \
   python=${PYTHONV3} \
   -sBZIP2_INCLUDE=${BZ2LIB_ROOT}/include \
   -sBZIP2_LIBPATH=${BZ2LIB_ROOT}/lib \
   -sZLIB_INCLUDE=${ZLIB_ROOT}/include \
   -sZLIB_LIBPATH=${ZLIB_ROOT}/lib \
   -sLZMA_INCLUDE=${XZ_ROOT}/include \
   -sLZMA_LIBPATH=${XZ_ROOT}/lib \
   -sZSTD_INCLUDE=${ZSTD_ROOT}/include \
   -sZSTD_LIBPATH=${ZSTD_ROOT}/lib \
   stage

%install
mkdir -p %{i}/lib %{i}/include
# copy files around in their final location.
# We use tar to reduce the number of processes required
# and because we need to build the build hierarchy for
# the files that we are copying.
pushd stage/lib
  find . -name "*.%{dynamic_lib_ext}*" -type f | tar cf - -T - | (cd %{i}/lib; tar xfp -)
  find . -name "*.cmake" -type f | tar cf - -T - | (cd %{i}/lib; tar xfp -)
popd
find boost -name '*.[hi]*' | tar cf - -T - | ( cd %{i}/include; tar xfp -)

# relocate the CMake files
find %{i}/lib/cmake -name '*.cmake' | xargs sed -i \
  -e's#%{_builddir}/%{n}-%{realversion}/stage#%{i}#g' \
  -e's#_BOOST_INCLUDEDIR "${_BOOST_CMAKEDIR}/../../../"#_BOOST_INCLUDEDIR "${_BOOST_CMAKEDIR}/../../include/"#g'

for l in $(find %{i}/lib -name "*.%{dynamic_lib_ext}.*")
do
  ln -s $(basename ${l}) $(echo ${l} | sed -e "s|[.]%{dynamic_lib_ext}[.].*|.%{dynamic_lib_ext}|")
done

cp %{_sourcedir}/boost_modulemap %{i}/include/boost/module.modulemap
%post
%relocateConfigAll lib/cmake *.cmake
