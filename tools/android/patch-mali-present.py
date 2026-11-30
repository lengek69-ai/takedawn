#!/usr/bin/env python3
"""Patch the checked-out xboxrecomp Android presenter for ARM Mali WSI."""

from pathlib import Path
import sys

HELPER = "\n#if defined(__ANDROID__)\n/*\n * Mali's Android WSI driver faults inside vkCmdBeginRendering when asked to\n * clear an acquired swapchain image. Discard the acquired image and transition\n * it directly to TRANSFER_DST. The game blit draws the picture; letterbox\n * pixels are intentionally unspecified in this diagnostic build.\n */\nstatic void fbv_prepare_arm_swapchain(VkCommandBuffer cb, uint32_t idx)\n{\n    VkImageMemoryBarrier2 b;\n    VkDependencyInfo di;\n\n    memset(&b, 0, sizeof b);\n    b.sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER_2;\n    b.srcStageMask = VK_PIPELINE_STAGE_2_NONE;\n    b.dstStageMask = VK_PIPELINE_STAGE_2_ALL_TRANSFER_BIT;\n    b.dstAccessMask = VK_ACCESS_2_TRANSFER_WRITE_BIT;\n    b.oldLayout = VK_IMAGE_LAYOUT_UNDEFINED;\n    b.newLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;\n    b.srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;\n    b.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;\n    b.image = s_sc_img[idx];\n    b.subresourceRange.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;\n    b.subresourceRange.levelCount = 1;\n    b.subresourceRange.layerCount = 1;\n    memset(&di, 0, sizeof di);\n    di.sType = VK_STRUCTURE_TYPE_DEPENDENCY_INFO;\n    di.imageMemoryBarrierCount = 1;\n    di.pImageMemoryBarriers = &b;\n    vkCmdPipelineBarrier2(cb, &di);\n\n    {\n        static int said;\n        if (!said++)\n            fprintf(stderr, LOGP \"ARM Android swapchain clear skipped; image transitioned to TRANSFER_DST\\n\");\n    }\n}\n#endif\n\n"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"expected exactly one {label} anchor, found {count}; toolkit source changed")
    return source.replace(old, new, 1)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: patch-mali-present.py <xboxrecomp-checkout>")
    root = Path(sys.argv[1])
    path = root / "src/video/fb_present_vulkan.c"
    if not path.is_file():
        raise SystemExit(f"Vulkan presenter not found: {path}")

    source = path.read_text(encoding="utf-8")
    if "fbv_prepare_arm_swapchain" in source:
        print("ARM/Mali Android presenter workaround already present")
        return

    anchor = "int fbv_present(SDL_Window *win, int k, uint32_t fw, uint32_t fh, int filter,\n"
    source = replace_once(source, anchor, HELPER + anchor, "fbv_present")

    old_block = """    {
        /* From the acquire: chained to the semaphore wait (transfer stage),
         * the old contents discarded. */
        VkImageMemoryBarrier2 b;
        VkDependencyInfo di;
        memset(&b, 0, sizeof b);
        b.sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER_2;
        b.srcStageMask = VK_PIPELINE_STAGE_2_ALL_TRANSFER_BIT;
        b.dstStageMask = VK_PIPELINE_STAGE_2_ALL_TRANSFER_BIT;
        b.dstAccessMask = VK_ACCESS_2_TRANSFER_WRITE_BIT;
        b.oldLayout = VK_IMAGE_LAYOUT_UNDEFINED;
        b.newLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
        b.srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
        b.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
        b.image = s_sc_img[idx];
        b.subresourceRange.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
        b.subresourceRange.levelCount = 1;
        b.subresourceRange.layerCount = 1;
        memset(&di, 0, sizeof di);
        di.sType = VK_STRUCTURE_TYPE_DEPENDENCY_INFO;
        di.imageMemoryBarrierCount = 1;
        di.pImageMemoryBarriers = &b;
        vkCmdPipelineBarrier2(cb, &di);
    }
    memset(&black, 0, sizeof black);
    black.float32[3] = 1.0f;
    memset(&rr, 0, sizeof rr);
    rr.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
    rr.levelCount = 1;
    rr.layerCount = 1;
    vkCmdClearColorImage(cb, s_sc_img[idx], VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, &black, 1, &rr);
"""
    new_block = """    memset(&black, 0, sizeof black);
    black.float32[3] = 1.0f;
    memset(&rr, 0, sizeof rr);
    rr.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
    rr.levelCount = 1;
    rr.layerCount = 1;
#if defined(__ANDROID__)
    if (C->props.vendorID == 0x13B5u) {
        fbv_prepare_arm_swapchain(cb, idx);
    } else
#endif
    {
        /* From the acquire: chained to the semaphore wait (transfer stage),
         * the old contents discarded. */
        VkImageMemoryBarrier2 b;
        VkDependencyInfo di;
        memset(&b, 0, sizeof b);
        b.sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER_2;
        b.srcStageMask = VK_PIPELINE_STAGE_2_ALL_TRANSFER_BIT;
        b.dstStageMask = VK_PIPELINE_STAGE_2_ALL_TRANSFER_BIT;
        b.dstAccessMask = VK_ACCESS_2_TRANSFER_WRITE_BIT;
        b.oldLayout = VK_IMAGE_LAYOUT_UNDEFINED;
        b.newLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
        b.srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
        b.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
        b.image = s_sc_img[idx];
        b.subresourceRange.aspectMask = VK_IMAGE_ASPECT_COLOR_BIT;
        b.subresourceRange.levelCount = 1;
        b.subresourceRange.layerCount = 1;
        memset(&di, 0, sizeof di);
        di.sType = VK_STRUCTURE_TYPE_DEPENDENCY_INFO;
        di.imageMemoryBarrierCount = 1;
        di.pImageMemoryBarriers = &b;
        vkCmdPipelineBarrier2(cb, &di);
        vkCmdClearColorImage(cb, s_sc_img[idx], VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                             &black, 1, &rr);
    }
"""
    source = replace_once(source, old_block, new_block, "swapchain clear block")

    wait_anchor = """int fbv_present(SDL_Window *win, int k, uint32_t fw, uint32_t fh, int filter,
                const char *shot_path, uint32_t flip)
{
    VkCommandBuffer cb;
    VkCommandBufferBeginInfo bi;
    VkClearColorValue black;
    VkImageSubresourceRange rr;
    VkSubmitInfo si;
    VkPresentInfoKHR pi;
    VkPipelineStageFlags ws = VK_PIPELINE_STAGE_TRANSFER_BIT;
    uint32_t idx = 0;
    int dw = 0, dh = 0, shot;
    VkResult r, pr;
    int hdr;
    VkImage dimg;            /* where the frame is scaled to: the swapchain image, or s_hcomp */
    int new_frame;           /* a new game frame, not a redraw (frame pacing) */
    uint64_t t_call0;        /* the call's start, for the counters line */
    int fmt_odd;             /* the slot is not in the swapchain's format (an HDR switch) */

    if (!C || gpu_gone())
        return 0;
"""
    wait_replacement = wait_anchor + """#if defined(__ANDROID__)
    /* The Mali clear uses color output, so acquire must gate that stage too. */
    if (C->props.vendorID == 0x13B5u)
        ws = VK_PIPELINE_STAGE_ALL_COMMANDS_BIT;
#endif
"""
    source = replace_once(source, wait_anchor, wait_replacement, "present entry")

    blit_anchor = """            vkCmdBlitImage(cb, bsrc, bsrc_layout, dimg,
                           VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &b,
                           lin ? VK_FILTER_LINEAR : VK_FILTER_NEAREST);"""
    blit_replacement = """            if (C->props.vendorID == 0x13B5u) {
                static unsigned trace_count;
                if (trace_count < 16) {
                    unsigned n = trace_count++;
                    VkFormat sfmt = bsrc == s_slot[k].img ? s_slot[k].format : VK_FORMAT_UNDEFINED;
                    fprintf(stderr, LOGP "Mali blit #%u begin: flip=%u slot=%d flight=%d image=%u/%u src=0x%llx srcFmt=%#x srcLayout=%d srcRect=(%d,%d)-(%d,%d) dst=0x%llx dstFmt=%#x dstRect=(%d,%d)-(%d,%d) filter=%s\\n",
                            n, flip, k, s_fi, idx, s_sc_n,
                            (unsigned long long)(uintptr_t)bsrc, (unsigned)sfmt, (int)bsrc_layout,
                            sr.x, sr.y, sr.x + sr.w, sr.y + sr.h,
                            (unsigned long long)(uintptr_t)dimg, (unsigned)s_sc_fmt,
                            r2.x, r2.y, r2.x + r2.w, r2.y + r2.h,
                            lin ? "linear" : "nearest");
                    fflush(stderr);
                }
            }
            vkCmdBlitImage(cb, bsrc, bsrc_layout, dimg,
                           VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &b,
                           lin ? VK_FILTER_LINEAR : VK_FILTER_NEAREST);
            if (C->props.vendorID == 0x13B5u) {
                static unsigned trace_count;
                if (trace_count < 16) {
                    unsigned n = trace_count++;
                    fprintf(stderr, LOGP "Mali blit #%u end: flip=%u image=%u\\n",
                            n, flip, idx);
                    fflush(stderr);
                }
            }"""

    path.write_text(source, encoding="utf-8")
    print("Applied ARM/Mali Android swapchain-clear workaround to", path)


if __name__ == "__main__":
    main()
