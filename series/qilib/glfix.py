"""Make ManimGL draw correctly when PyOpenGL and ModernGL load different OpenGL libraries.

ManimGL sends a few calls (blending, and the final copy of each frame) through PyOpenGL and
everything else through ModernGL. If a conda env brings its own libGL, the two can end up in
different libraries: the PyOpenGL calls then do nothing and every frame is saved black, without
an error. Here those few calls go through ModernGL's own context instead. Importing this module
applies the change; the picture is unchanged on machines that already worked.
"""
import manimlib.camera.camera as _cam
import manimlib.shader_wrapper as _sw


class _GL:
    GL_CLIP_DISTANCE0 = 0x3000
    GL_DEPTH_TEST = 0x0B71
    GL_ONE = 1
    GL_SRC_ALPHA = 0x0302
    GL_ONE_MINUS_SRC_ALPHA = 0x0303
    GL_ONE_MINUS_DST_ALPHA = 0x0305
    GL_FUNC_ADD = 0x8006
    GL_MIN = 0x8007
    GL_MAX = 0x8008
    ctx = None
    depth = False

    def glEnable(self, cap):
        self.ctx.enable_direct(cap)

    def glGetBooleanv(self, _depth_test):
        return self.depth

    def glBlendFunc(self, src, dst):
        self.ctx.blend_func = (src, dst)

    def glBlendFuncSeparate(self, *factors):
        self.ctx.blend_func = factors

    def glBlendEquation(self, eq):
        self.ctx.blend_equation = eq


_gl = _GL()
_init_context = _cam.Camera.init_context
_set_depth = _sw.ShaderWrapper.set_ctx_depth_test


def _init(self):
    _init_context(self)
    _gl.ctx = self.ctx


def _depth(self, enable=True):
    _gl.ctx, _gl.depth = self.ctx, bool(enable)
    _set_depth(self, enable)


def _blit(self, src_fbo, dst_fbo):
    self.ctx.copy_framebuffer(dst_fbo, src_fbo)


_cam.Camera.init_context = _init
_cam.Camera.blit = _blit
_sw.ShaderWrapper.set_ctx_depth_test = _depth
_sw.gl = _gl
