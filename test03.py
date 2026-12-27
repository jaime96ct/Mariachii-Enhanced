# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import tempfile,subprocess
root=Path('work/enhanced')
p=(root/'shader/pipeline_cache.cpp').read_text()
o=(root/'ui/perf_overlay.cpp').read_text()
reserve=p[p.index('    size_t ubo_slots'):p.index('    uint32_t extra_slots')]
stats=o[o.index('    if (s.frame_dt_ms > 0)'):o.index('    if (s.window_peak_ms')]
fmt=o[o.index('std::snprintf(buf, sizeof(buf), "AVG'):o.index('        Text(r, 26, foot')]
src=r"""
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <cstdio>
#include <cstring>
#include <random>
#include <vector>
struct Binding{unsigned type;};
struct Pipeline{
 std::vector<Binding> bindings;
 std::vector<uint8_t> resolve_binding_indices,ubo_binding_indices,ssbo_binding_indices,tex_binding_indices;
};
int main(){
 std::mt19937 rng(31);
 unsigned old=0,newcalls=0;
 for(unsigned n=0;n<10000;n++){
  Pipeline cp;
  for(unsigned i=0,m=rng()%301;i<m;i++){
   cp.bindings.push_back({unsigned(rng()%7)});
   if(i<256 && cp.bindings.back().type) cp.resolve_binding_indices.push_back(i);
  }
  Pipeline ref=cp;
  """+reserve+"""
  auto build=[](Pipeline& x,unsigned& calls){
    auto push=[&](auto& v,uint8_t i){calls+=v.capacity()==v.size();v.push_back(i);};
    for(size_t i=0;i<x.bindings.size()&&i<256;++i)
      if(!x.bindings[i].type) push(x.ubo_binding_indices,i);
    for(auto i:x.resolve_binding_indices){
      switch(x.bindings[i].type){
        case 1: push(x.ssbo_binding_indices,i);break;
        case 2:case 4:case 5:push(x.tex_binding_indices,i);break;
      }
    }
  };
  build(ref,old);
  unsigned extra=0;
  build(cp,extra);
  assert(!extra);
  newcalls+=(ubo_slots!=0)+(ssbo_slots!=0)+(tex_slots!=0);
  assert(cp.ubo_binding_indices==ref.ubo_binding_indices);
  assert(cp.ssbo_binding_indices==ref.ssbo_binding_indices);
  assert(cp.tex_binding_indices==ref.tex_binding_indices);
 }
 printf("10000 synthetic cases, capacity growths %u -> %u\\n",old,newcalls);
 double session_ms_=0;
 uint64_t over50_=0,sample_count_=0;
 char buf[128];
 for(float t:{20.f,50.f,130.f}){
    struct {float frame_dt_ms;} s{t};
    """+stats+"""
    ++sample_count_;
 }
 """+fmt+"""
 puts(buf);
 assert(!strcmp(buf,"AVG 15.0   >50ms 1"));
}
"""
with tempfile.TemporaryDirectory() as d:
 exe=d+'/check'
 subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror','-O2','-x','c++','-','-o',exe],input=src,text=True,check=True)
 subprocess.run([exe],check=True)
