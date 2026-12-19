### RPM external lhapdf 6.5.6
%define setsversion 6.5.1c

# The original HepForge archive URL returns HTTP 404:
# http://www.hepforge.org/archive/lhapdf/LHAPDF-%{realversion}.tar.gz
# The new HepForge download endpoint is protected by Anubis,
# preventing automated downloads. Use the Gentoo mirror instead.
Source: https://distfiles.gentoo.org/distfiles/48/lhapdf-%{realversion}.tar.gz
Source1: lhapdf_makeLinks
Source2: https://lhapdfsets.web.cern.ch/current/MSTW2008nlo68cl.tar.gz
Source3: lhapdf_pdfsetsindex
Requires: python3
BuildRequires: py3-cython

%define keep_archives true

%prep
%setup -q -n LHAPDF-%{realversion}

PYTHON=$(which python3) \
  ./configure --prefix=%{i} \
  --enable-python

# Delete wrappers/python/lhapdf.cpp and re-generate with newer cython
rm -f wrappers/python/lhapdf.cpp

%build
sed -i '/yaml-cpp\/null.h/a #include <cstdint>' src/yamlcpp/emitterutils.cpp
make all %makeprocesses 

%install
make install 
mkdir -p %{i}/share/LHAPDF
cd %{i}/share/LHAPDF
cp %{_sourcedir}/MSTW2008nlo68cl.tar.gz .
tar xvfz MSTW2008nlo68cl.tar.gz
rm -f MSTW2008nlo68cl.tar.gz
chmod a+x %{_sourcedir}/lhapdf_makeLinks
%{_sourcedir}/lhapdf_makeLinks %{setsversion}
rm -f pdfsets.index
cp -f %{_sourcedir}/lhapdf_pdfsetsindex pdfsets.index
cd -

# Remove all libtool archives and docs
find %{i} -name '*.la' -exec rm -f {} \;
rm -rf %{i}/share/doc

%post
%{relocateConfig}bin/lhapdf-config
%{relocateConfig}bin/lhapdf
