# SPDX-License-Identifier: GPL-3.0-only
"""Run in the verified, unmodified source tree. No cross-compiler needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys
kit=Path(__file__).resolve().parent
def section(src,a,b):
    start=src.index(a)
    return src[start:src.index(b,start)+len(b)]
def generate(root,name):
    cpp=(root/'shader/pipeline_cache.cpp').read_text()
    tex=(root/'gpu/texture_cache.cpp').read_text()
    vi=section(cpp, '    std::vector<VkVertexInputBindingDescription> v_bindings;' if name=='original' else '    VkVertexInputBindingDescription v_bindings[16];','vi.pVertexAttributeDescriptions =')
    vi=cpp[cpp.index(vi):cpp.index(';',cpp.index(vi)+len(vi))+1]
    lru=section(tex,'std::vector<std::pair<uint32_t, uint32_t>> lru;', 'return a.first < b.first; });')
    return '''
namespace '''+name+''' {
Result vertex(bool dyn_vi,const uint32_t* vtx_attrib_regs,const uint32_t* vb_stride,uint32_t vb_instanced_mask){
'''+vi+'''
    Result out;
    assert(bool(vi.vertexBindingDescriptionCount)==bool(vi.pVertexBindingDescriptions));
    assert(bool(vi.vertexAttributeDescriptionCount)==bool(vi.pVertexAttributeDescriptions));
    for(unsigned i=0;i<vi.vertexBindingDescriptionCount;++i){
        auto b=vi.pVertexBindingDescriptions[i]; out.insert(out.end(),{b.binding,b.stride,uint32_t(b.inputRate)});
    }
    out.push_back(~0u);
    for(unsigned i=0;i<vi.vertexAttributeDescriptionCount;++i){
        auto a=vi.pVertexAttributeDescriptions[i];out.insert(out.end(),{a.location,a.binding,uint32_t(a.format),a.offset});
    }
    return out;
}
auto rank(const std::vector<Entry>& entries_,[[maybe_unused]] size_t active_count_){
    constexpr size_t kReservedTextures=3;
    constexpr uint32_t lru_min_age=16, dense_lru_age=90, cur_frame_=1000;
    auto can_evict_sparse_array=[](const Entry& e,uint32_t a){return e.sparse_idx>=0 && e.last_frame+a<1000;};
    '''+lru+'''
    return lru;
}
}
'''
header='''
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <vector>
#include <random>
#include "gpu/tegra_regs.h"
using namespace mariachii;
using Result=std::vector<uint32_t>;
struct Entry { uint32_t gpu_va, last_frame; int sparse_idx,sparse_vol_idx; };
'''
main='''
int main(){
    std::mt19937 rng(2026);
    uint32_t regs[32],stride[16];
    for(auto& v:stride)v=rng();
    for(unsigned n=0;n<20000;n++){
        for(unsigned i=0;i<32;i++)regs[i]=n ? rng() : ((7u<<27)|(1u<<21)|(i%16));
        const auto mask=rng();
        auto a=n%17==1 ? nullptr:regs;
        auto b=n%23==1 ? nullptr:stride;
        bool dyn=n%7==1;
        auto x=original::vertex(dyn,a,b,mask);
        assert(x==candidate::vertex(dyn,a,b,mask));
        if(!n)assert(x.size()==16*3+1+32*4);
    }
    for(unsigned n=0;n<500;n++){
        std::vector<Entry> v(n==0?16384:3+rng()%2048);
        size_t active=3;
        for(size_t i=3;i<v.size();i++){
            v[i]={unsigned(n && rng()%3==0),unsigned(rng()%1010),rng()%4?-1:0,-1};
            active+=v[i].gpu_va;
        }
        auto x=original::rank(v,active),y=candidate::rank(v,active);
        assert(x==y);
        if(n==0)std::printf("Empty table scratch bytes: %zu -> %zu\\n",x.capacity()*sizeof(x[0]),y.capacity()*sizeof(y[0]));
    }
    puts("20000 vertex + 500 texture cases OK");
}
'''
with TemporaryDirectory() as d:
    root=Path(d)
    for f in ('shader/pipeline_cache.cpp','gpu/texture_cache.cpp'):
        (root/f).parent.mkdir()
        (root/f).write_bytes(Path(f).read_bytes())
    subprocess.run(['patch','--fuzz=0','-p1','-i',str(kit/'alloc.diff')],cwd=root,check=True)
    src=header+generate(Path('.'),'original')+generate(root,'candidate')+main
    cmd=['g++','-std=c++20','-Wall','-Wextra','-Werror','-O1','-I.','-Isources/PS5_Mesa/include','-x','c++','-','-o',d+'/test']
    if '--sanitize' in sys.argv: cmd+=['-fsanitize=address,undefined','-fno-sanitize-recover=all','-no-pie']
    subprocess.run(cmd,input=src,text=True,check=True)
    subprocess.run([d+'/test'],check=True)
