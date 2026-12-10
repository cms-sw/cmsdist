### RPM external sccache 0.21.0
## NOCOMPILER
%define sccache_arch %{_arch}-unknown-linux-musl
Source0: https://github.com/mozilla/sccache/releases/download/v%{realversion}/%{n}-v%{realversion}-%{sccache_arch}.tar.gz

%prep
%setup -n %{n}-v%{realversion}-%{sccache_arch}

%build
:

%install
install -D -m 0755 sccache %{i}/bin/sccache
