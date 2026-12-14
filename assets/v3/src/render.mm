#import <Metal/Metal.h>
#include <cstdio>
static id<MTLDevice> gpu;
static id<MTLCommandQueue> queue;
static id<MTLRenderPipelineState> renderer;
static id<MTLTexture> colorTex,zTex,target;
static id<MTLBuffer> indexBuf;
static int count;
static id<MTLTexture> create(int w,int h,MTLPixelFormat format,MTLTextureUsage use) {
 auto td=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format width:w height:h mipmapped:NO];
 td.usage=use;td.storageMode=MTLStorageModeShared;
 return [gpu newTextureWithDescriptor:td];
}
extern "C" int setup(const char* src,int w,int h) {
 @autoreleasepool {
 gpu=MTLCreateSystemDefaultDevice();if(!gpu)return -1;
 NSError* err=nil;
 auto lib=[gpu newLibraryWithSource:[NSString stringWithUTF8String:src] options:nil error:&err];
 if(!lib){fprintf(stderr,"%s\n",err.localizedDescription.UTF8String);return -2;}
 auto d=[MTLRenderPipelineDescriptor new];
 d.vertexFunction=[lib newFunctionWithName:@"project"];d.fragmentFunction=[lib newFunctionWithName:@"expose"];
 d.colorAttachments[0].pixelFormat=MTLPixelFormatBGRA8Unorm;
 renderer=[gpu newRenderPipelineStateWithDescriptor:d error:&err];
 if(!renderer){fprintf(stderr,"%s\n",err.localizedDescription.UTF8String);return -3;}
 queue=[gpu newCommandQueue];target=create(w,h,MTLPixelFormatBGRA8Unorm,MTLTextureUsageRenderTarget);
 int X=512,Y=288;count=6*X*Y;
 indexBuf=[gpu newBufferWithLength:count*4 options:MTLResourceStorageModeShared];unsigned int *p=(unsigned int*)indexBuf.contents;
 for(int j=0;j<Y;j++)for(int i=0;i<X;i++){
  int a=j*(X+1)+i,b=a+X+1;
  *p++=a;*p++=b;*p++=a+1;*p++=a+1;*p++=b;*p++=b+1;
 }
 return 0;
 }
}
extern "C" void plate(void* img,void* z,int w,int h){
 @autoreleasepool{
 colorTex=create(w,h,MTLPixelFormatBGRA8Unorm,MTLTextureUsageShaderRead);
 zTex=create(w,h,MTLPixelFormatR32Float,MTLTextureUsageShaderRead);
 [colorTex replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:img bytesPerRow:w*4];
 [zTex replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:z bytesPerRow:w*4];
 }
}
extern "C" void frame(float *params,void *result) {
 @autoreleasepool{
 auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
 pass.colorAttachments[0].texture=target;pass.colorAttachments[0].loadAction=MTLLoadActionClear;pass.colorAttachments[0].storeAction=MTLStoreActionStore;
 auto cb=[queue commandBuffer];auto e=[cb renderCommandEncoderWithDescriptor:pass];[e setRenderPipelineState:renderer];
 [e setVertexTexture:zTex atIndex:0];[e setVertexBytes:params length:64 atIndex:0];[e setFragmentBytes:params length:64 atIndex:0];
 [e setFragmentTexture:colorTex atIndex:0];[e setFragmentTexture:zTex atIndex:1];
 [e drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:count indexType:MTLIndexTypeUInt32 indexBuffer:indexBuf indexBufferOffset:0];
 [e endEncoding];[cb commit];[cb waitUntilCompleted];
 if(cb.error){fprintf(stderr,"GPU error\n");abort();}
 [target getBytes:result bytesPerRow:target.width*4 fromRegion:MTLRegionMake2D(0,0,target.width,target.height) mipmapLevel:0];
 }
}
