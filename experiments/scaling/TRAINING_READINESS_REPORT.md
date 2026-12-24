# Training readiness report

The tiny CPU configuration is the recommended local diagnostic. The small configuration is the first candidate to profile on a compatible Colab T4; medium and large require measured GPU memory before execution. Estimates include parameters, gradients, FP32 Adam states and a conservative activation term, but are not substitutes for peak-memory measurements. No production training was started and scaling does not imply improved language intelligence.
