// Double-edge swaps on a binary sign x unit matrix. Optional stratum restricts
// exchanges to units of the same size or of the same artifact class and size.
// Symmetric proposals include rejections. Each simulation restarts at the data.
#include <cstdint>
#include <random>
#include <vector>
#include <algorithm>
extern "C" int mix(uint8_t* mat,int n,int m,int* group,int ng,int passes,uint64_t seed){
    std::mt19937_64 rng(seed);
    std::vector<std::vector<std::pair<int,int>>> bins(ng);
    for(int i=0;i<n;i++) for(int j=0;j<m;j++) if(mat[i*m+j]) bins[group[j]].push_back({i,j});
    int changes=0;
    for(auto &edges:bins){
        if(edges.size()<2)continue;
        std::uniform_int_distribution<int> pick(0,int(edges.size()-1));
        for(size_t k=0;k<passes*edges.size();k++){
            auto &a=edges[pick(rng)],&b=edges[pick(rng)];
            int i=a.first*m,j=b.first*m,x=a.second,y=b.second;
            if(!mat[i+y] && !mat[j+x]){
                mat[i+x]=mat[j+y]=0;mat[i+y]=mat[j+x]=1;
                std::swap(a.second,b.second);changes++;
            }
        }
    }
    return changes;
}
