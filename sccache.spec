%define sccache_version 0.21.0
### RPM external sccache %{sccache_version}

%ifarch x86_64
%define sccache_arch x86_64-unknown-linux-musl
%endif
%ifarch aarch64
%define sccache_arch aarch64-unknown-linux-musl
%endif

Source0: https://github.com/mozilla/sccache/releases/download/v%{sccache_version}/sccache-v%{sccache_version}-%{sccache_arch}.tar.gz

%prep
%setup -q -c -T
tar -xzf %{SOURCE0}

%build
:

%install
install -D -m 0755 \
    sccache-v%{sccache_version}-%{sccache_arch}/sccache \
    %{i}/bin/sccache
