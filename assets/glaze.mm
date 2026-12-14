#import <Metal/Metal.h>
#include <cstdio>
static id<MTLDevice> gpu;
static id<MTLComputePipelineState> shader;
static id<MTLCommandQueue> q;
static id<MTLBuffer> input,output;
extern "C" int initialize(const char* src) {
 @autoreleasepool{
 gpu=MTLCreateSystemDefaultDevice(); if (!gpu)return -1;
 NSError* err=nil;
 id<MTLLibrary> lib=[gpu newLibraryWithSource:[NSString stringWithUTF8String:src] options:nil error:&err];
 if(!lib){fprintf(stderr,"%s\n",err.localizedDescription.UTF8String);return -2;}
 shader=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"glaze"] error:&err];
 if(!shader) return -3;
 q=[gpu newCommandQueue];return 0;
 }
}
extern "C" void filterFrame(void* addr,int w,int h,float t,float u,float m) {
 @autoreleasepool{
 size_t n=w*h*4;
 if(input.length!=n){input=[gpu newBufferWithLength:n options:MTLResourceStorageModeShared];output=[gpu newBufferWithLength:n options:MTLResourceStorageModeShared];}
 memcpy(input.contents,addr,n);
 id<MTLCommandBuffer> cb=[q commandBuffer]; id<MTLComputeCommandEncoder> e=[cb computeCommandEncoder];
 [e setComputePipelineState:shader];[e setBuffer:input offset:0 atIndex:0];[e setBuffer:output offset:0 atIndex:1];
 float a[]={float(w),float(h),t,u,m}; [e setBytes:a length:sizeof(a) atIndex:2];
 [e dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,16,1)];
 [e endEncoding];[cb commit];[cb waitUntilCompleted];if(cb.error){fprintf(stderr,"GPU error\n");abort();}
 memcpy(addr,output.contents,n);
 }
}
