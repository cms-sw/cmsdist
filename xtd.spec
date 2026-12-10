### RPM external xtd 1c7b7f98eb9975dbdf06de4f0cf36142fbcbc501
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
