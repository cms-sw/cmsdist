### RPM external alpaka 2.2.0-e705ec991d8b0f4c2e57e984a0970c7b15fd0a49
## NOCOMPILER

%define git_commit e705ec991d8b0f4c2e57e984a0970c7b15fd0a49

Source: https://github.com/alpaka-group/%{n}/archive/%{git_commit}.tar.gz

%prep
%setup -n %{n}-%{git_commit}

%build

%install
cp -ar include %{i}/include

%post
