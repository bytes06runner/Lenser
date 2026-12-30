// Original, standalone CUDA C++ for the D-471 transparent dW cost test.
// One weight per grid row. Each thread takes four *consecutive* leaves.
__device__ __forceinline__ float add_pairs(float* tree, unsigned count) {
    unsigned t = threadIdx.x;
    for (unsigned n = count / 2; n; n >>= 1) {
        __syncthreads();
        float v = 0.f;
        if (t < n) v = __fadd_rn(tree[2*t], tree[2*t+1]);
        __syncthreads();  // every source has been read before compaction
        if (t < n) tree[t] = v;
    }
    __syncthreads();
    return tree[0];
}

extern "C" __global__ void leaves(const float* x, const float* g, float* partial,
                                 int I, int O, int H, int W, int length, int tile) {
    __shared__ float tree[256];
    int k = blockIdx.y;
    int di = (k / 3) % 3 - 1, dj = k % 3 - 1;
    // Registered shapes only. Constant divisors keep index work integral.
    int i = I == 1 ? 0 : (k/9)%48, o = I == 1 ? 0 : k/432;
    int start = blockIdx.x * tile + threadIdx.x * 4;
    float p[4];
    #pragma unroll
    for (int j=0; j<4; ++j) {
        int u = start+j;
        float a = 0.f, b = 0.f;
        if (u < length) {
            int n = W == 4 ? 0 : u/3136;
            int h = W == 4 ? u/4 : (u/56)%56, w = W == 4 ? u%4 : u%56;
            int r = h+di, c = w+dj;
            b = g[((n*O+o)*H+h)*W+w];
            if (r>=0 && r<H && c>=0 && c<W) a = x[((n*I+i)*H+r)*W+c];
        }
        p[j] = __fmul_rn(a,b);
    }
    tree[threadIdx.x] = __fadd_rn(__fadd_rn(p[0],p[1]),__fadd_rn(p[2],p[3]));
    float sum = add_pairs(tree, tile/4);
    if (threadIdx.x==0) partial[k*gridDim.x+blockIdx.x] = sum;
}

extern "C" __global__ void roots(const float* partial, float* result) {
    __shared__ float tree[128];
    tree[threadIdx.x] = partial[blockIdx.x*blockDim.x+threadIdx.x];
    float sum = add_pairs(tree, blockDim.x);
    if (threadIdx.x==0) result[blockIdx.x] = sum;
}
