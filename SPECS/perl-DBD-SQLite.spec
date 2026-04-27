# RU: Вспомогательный путь для perl_vendorarch при кросс-сборке (сохраняем поведение исходного spec).
# EN: Helper path for perl_vendorarch when cross-building (preserve original spec behavior).
%define perl_vendorarchdir %(test %{_host} == %{_build} && echo %{perl_vendorarch} || echo %{perl_vendorarch} | sed 's/x86_64-linux-thread-multi/%{_arch}-linux/')

Name:           perl-DBD-SQLite
Version:        1.76
Release:        1%{?dist}
Summary:        Utility for working with SQLite databases in Perl
Summary(ru):    Утилита для работы с базами данных SQLite в Perl

License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/dist/DBD-SQLite
Source0:        https://cpan.metacpan.org/authors/id/I/IS/ISHIGAKI/DBD-SQLite-%{version}.tar.gz
Patch0:         use-system-sqlite.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  perl
BuildRequires:  perl-DBI
BuildRequires:  sqlite-devel

Requires:       perl
Requires:       perl-DBI
Requires:       sqlite-libs

%description
DBD::SQLite is a Perl DBI driver for SQLite. It allows Perl applications to
access SQLite databases through the standard DBI API.

%description -l ru
DBD::SQLite — драйвер DBI для SQLite. Он позволяет приложениям на Perl
использовать базы данных SQLite через стандартный API DBI.

%prep
%autosetup -n DBD-SQLite-%{version}

# RU: Апстрим поставляет встроенный sqlite; удаляем его и используем системную библиотеку.
# EN: Upstream ships bundled sqlite; remove it and use the system library.
rm -f sqlite*

%build
PERL_MM_USE_DEFAULT=1 \
CFLAGS="%{optflags}" \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    AR=%{_host}-ar \
    CC=%{_host}-gcc \
    LD=%{_host}-gcc \
    OPTIMIZE="%{optflags}"

%if "%{_host}" != "%{_build}"
# RU: Правки для кросс-сборки (сохраняем поведение исходного spec).
# EN: Cross-build adjustments (preserve original spec behavior).
ln -s /target-%{_arch}%{perl_privlib}/%{_arch}-linux %{perl_privlib}/%{_arch}-linux
ln -s /target-%{_arch}%{perl_vendorlib}/%{_arch}-linux %{perl_vendorlib}/%{_arch}-linux
sed -i 's/x86_64-linux-thread-multi/%{_arch}-linux/' Makefile
%endif

%make_build

%install
make %{?_smp_mflags} pure_install DESTDIR=%{buildroot}

# RU: Удаляем мусор Perl, который не нужен во время выполнения.
# EN: Remove Perl build artifacts not needed at runtime.
find %{buildroot} -type f -name perllocal.pod -delete
find %{buildroot} -type f -name .packlist -delete
find %{buildroot} -type f -name '*.bs' -size 0 -delete

%perl_process_packlist
%perl_gen_filelist

%{_fixperms} -c %{buildroot}

%check
%make_build test

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files -f %{name}.files

%changelog
* Tue Jan 20 2026 NiceOS Team <niceos@ncsgp.ru> - 1.76-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
