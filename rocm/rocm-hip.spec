## INCLUDE rocm/flags
### RPM external rocm-hip %{rocm_version_num}
## INITENV SET HIP_PATH %{i}
## INITENV SET HIP_CLANG_PATH ${ROCM_LLVM_ROOT}/lib/llvm/bin
## INITENV HIP_PLATFORM amd
Patch0: patches/rocm-systems-issue10529
Patch1: patches/rocm-gcc1621-noinline
BuildRequires: py3-CppHeaderParser hrr
Requires: rocm-llvm rocm-core rocr-runtime rocprofiler-register numactl python3 rocm-comgr
Provides: perl(URI::Escape)
%define ROCMPostPrep patch -p3 -i %{PATCH0} && patch -p3 -i %{PATCH1}; sed -i 's|${CMAKE_CURRENT_SOURCE_DIR}/../../../../hrr/include|${HRR_ROOT}/include|' hipamd/src/hrr/CMakeLists.txt 
%define rocm_project clr
%define cmake_args -DHRR_ROOT=$HRR_ROOT -DHIP_COMMON_DIR=${ROCM_SOURCES_ROOT}/rocm-systems/projects/hip -DHIP_PLATFORM=amd -DCLR_BUILD_HIP=ON -DCLR_BUILD_OCL=OFF -DHIP_INSTALLS_HIPCC=ON -DHIPCC_BIN_DIR=${ROCM_LLVM_ROOT}/bin -DCMAKE_C_COMPILER=${ROCM_LLVM_ROOT}/bin/amdclang -DCMAKE_CXX_COMPILER=${ROCM_LLVM_ROOT}/bin/amdclang++ -DCMAKE_INSTALL_LIBDIR=lib -DHSA_PATH=${HSA_ROCR_ROOT} -DROCM_PATH=${ROCM_LLVM_ROOT} -DDEVICE_LIB_PATH=${ROCM_LLVM_ROOT}/amdgcn/bitcode -DLLVM_DIR=${ROCM_LLVM_ROOT}/lib/llvm/lib/cmake/llvm -DCMAKE_BUILD_TYPE=RelWithDebInfo
## INCLUDE rocm/systems-build
