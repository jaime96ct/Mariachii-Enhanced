# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import tempfile, subprocess
s=Path('work/enhanced/gpu/parallel_recorder_draws.cpp').read_text()
a=s.index('        if (dr != nullptr && dr->vb_valid_mask')
b=s.index('        if (__builtin_expect(missing_vb',a)
code=r"""
#include <cassert>
#include <random>
#include <cstdio>
#include <cstdint>
using VkBuffer=uint64_t;
using VkDeviceSize=uint64_t;
constexpr unsigned kMaxVbStreams=16;
struct Mock{
 unsigned long long bytes=0,calls=0;
 uint64_t buf[16]{},off[16]{};
 void CmdBindVertexBuffers(int,unsigned first,unsigned count,const uint64_t* v,const uint64_t* o){
  assert(count && first+count<=16);
  bytes+=count; ++calls;
  for(unsigned i=0;i<count;++i){buf[first+i]=v[i];off[first+i]=o[i];}
 }
};
int main(){
 std::mt19937 rng(412);
 for(unsigned init:{0u,16u}){
 Mock actual,ref; auto ctx_=&actual;
 unsigned bound_vb_cnt=init; uint16_t bound_vb_ssbo_mask=0;
 uint64_t bound_vb_off[16]{},vbs_const[16],vtx_handle=1,ssbo_handle=2;
 int cb=0;
 for(unsigned i=0;i<16;++i){vbs_const[i]=1;actual.buf[i]=ref.buf[i]=init?1:0;}
 struct Draw{uint16_t vb_valid_mask,vb_in_ssbo_mask; uint64_t host_vb_off[16];} d{};
 auto dr=&d;
 for(unsigned n=0;n<100000;++n){
 if(n%7==0){d.vb_valid_mask=rng();d.vb_in_ssbo_mask=rng();}
 unsigned j=rng()%16;
 if(n%3)d.host_vb_off[j]=n%13?rng():UINT64_MAX-(n%2);
 bool missing_vb=false,missing=false;
 unsigned len=d.vb_valid_mask?32-__builtin_clz(unsigned(d.vb_valid_mask)):0;
 uint64_t v[16],o[16];bool change=false;
 for(unsigned i=0;i<len;++i){
 auto x=d.host_vb_off[i];
 missing|=(d.vb_valid_mask>>i&1)&&x==UINT64_MAX-1;
 v[i]=(d.vb_valid_mask&d.vb_in_ssbo_mask&(1u<<i))?2:1;
 o[i]=x<UINT64_MAX-1?x:0;
 change|=ref.buf[i]!=v[i]||ref.off[i]!=o[i];
 }
 if(change&&!missing)ref.CmdBindVertexBuffers(0,0,len,v,o);
 """+s[a:b].replace('ctx_->CmdBindVertexBuffers != nullptr','true')+r"""
 assert(missing==missing_vb && actual.calls==ref.calls);
 for(unsigned i=0;i<16;++i)assert(actual.buf[i]==ref.buf[i]&&actual.off[i]==ref.off[i]);
 }
 assert(actual.bytes<ref.bytes);
 printf("slots %llu -> %llu, calls %llu\n",ref.bytes,actual.bytes,actual.calls);
 }
}
"""
with tempfile.TemporaryDirectory() as d:
 subprocess.run(['g++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=undefined','-fno-sanitize-recover=all','-x','c++','-','-o',d+'/test'],input=code,text=True,check=True)
 subprocess.run([d+'/test'],check=True)
