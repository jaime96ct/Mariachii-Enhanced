# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import tempfile,subprocess
def part(path,start,end):
    s=Path(path).read_text()
    i=s.index(start)
    return s[i:s.index(end,i)]
calc=part('kernel/ipc_hle.cpp','float tmp[300];','\n        }')
fmt=part('ui/perf_overlay.cpp','if (last_.present_p99_ms','r.DrawRect(gx, gy, 162')
ready=part('kernel/ipc_hle_gpu.cpp','p99_ready = pres_fdt_filled_', ';')+';'
assign=part('kernel/ipc_hle_gpu.cpp','ps.present_p99_ms =',';')+';'
src=r"""
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
struct State { float pres_fdt_ring_[300]; uint32_t pres_fdt_filled_; double pres_cur_p99_ms_; };
struct Sample { float present_p99_ms; };
void check(uint32_t n, float typical, unsigned spikes, const char* expected){
    State state{}; State* self=&state;
    self->pres_fdt_filled_=n;
    std::fill_n(self->pres_fdt_ring_,n,typical);
    std::fill_n(self->pres_fdt_ring_,spikes,180.f);
    """+calc+"""
    auto pres_fdt_filled_=n;
    bool p99_ready=false;
    double cur_p99_ms=self->pres_cur_p99_ms_;
    Sample ps{};
    """+ready+assign+"""
    const Sample& last_=ps;
    char buf[128];
    """+fmt+"""
    assert(std::strcmp(buf,expected)==0);
}
int main(){
    check(299,16.67f,0,"P99 --");
    check(300,16.67f,0,"P99 16.7 ms");
    check(300,33.33f,0,"P99 33.3 ms");
    check(300,16.67f,3,"P99 16.7 ms");
    check(300,16.67f,4,"P99 180.0 ms");
}
"""
with tempfile.TemporaryDirectory() as d:
    exe=d+'/check'
    subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror','-x','c++','-','-o',exe],input=src,text=True,check=True)
    subprocess.run([exe],check=True)
print('5 casos P99 correctos')
