set -eu
cp -r volume-cartographer/libs/libigl_changes/include libigl-*/
f=volume-cartographer/libs/flatboi/flatboi.cpp
{
sed -n '1,28p' $f
echo 'struct WBLogger {template<typename... T> void log_stretch(T...a){} template<typename... T> void log_energy(T...a){}};'
sed -n '350,554p' $f
cat <<'EOF'
};
int main(int argc,char** argv){
 std::ifstream in(argv[1],std::ios::binary);
 int n,m;in.read((char*)&n,4);in.read((char*)&m,4);
 if(!in || n<=0||m<=0) return 1;
 Eigen::MatrixXd V(n,3),UV(n,2);Eigen::MatrixXi F(m,3);
 in.read((char*)V.data(),n*3*8);
 in.read((char*)UV.data(),n*2*8);
 in.read((char*)F.data(),m*3*4);
 if(!in || !V.allFinite()|| !UV.allFinite()||F.minCoeff()<0||F.maxCoeff()>=n)return 2;
 Flatboi fb(std::move(V),std::move(F),std::move(UV),std::atoi(argv[3]),igl::MappingEnergyType::SYMMETRIC_DIRICHLET,"");
 fb.conv_tol=0.0;
 auto [result,E]=fb.slim_run(nullptr);
 if(!result.allFinite()||!std::isfinite(E.back()))return 3;
 std::ofstream out(argv[2],std::ios::binary);
 out.write((char*)result.data(),n*2*8);
 return !out;
}
EOF
} >benchmark.cpp
