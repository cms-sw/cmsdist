### RPM external CLUEstering 2.14.3-aebfb52
## NOCOMPILER

%define commit aebfb526ce00b5dbf678c4df02b3c4ef82f1c0cd
%define branch main

Source: git+https://gitlab.cern.ch/kalos/%{n}.git?obj=%{branch}/%{commit}&export=%{n}-%{realversion}&output=/%{n}-%{realversion}-%{commit}.tgz
Requires: alpaka
Requires: boost

%prep
%setup -n %{n}-%{realversion}

%build

%install
cp -ar include %{i}/include
