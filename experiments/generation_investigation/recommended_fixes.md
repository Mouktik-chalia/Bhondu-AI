# Recommended fixes

1. Keep the current decoding implementation unchanged until a properly trained checkpoint exists.
2. Rename or supplement the historical repetition ratio with bounded duplicate fraction and repeated n-gram metrics; preserve old results.
3. Add EOS/PAD and whitespace-share reporting to evaluation outputs.
4. Expand legally cleared data and run controlled training before tuning decoding.
