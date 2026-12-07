### RPM external xtd c4bd9bf4f277bf8a094a300d17e5982edf3c313a
## NOCOMPILER

%define git_commit %{realversion}

Source: https://github.com/cms-patatrack/%{n}/archive/%{git_commit}.tar.gz

%prep
%setup -n %{n}-%{git_commit}

%build

%install
cp -ar LICENSE      %{i}/LICENSE
cp -ar README.md    %{i}/README.md
cp -ar include      %{i}/include

%post
