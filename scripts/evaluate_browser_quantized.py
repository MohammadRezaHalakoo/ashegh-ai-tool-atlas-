"""Compatibility regression for public Transformers.js conversion; no browser claim."""
import evaluate_semantic_search as e
e.MODEL="Xenova/multilingual-e5-small"
e.REV="761b726dd34fb83930e26aab4e9ac3899aa1fa78"
e.MODEL_PATH="onnx/model_quantized.onnx"
e.TOKENIZER_PATH="tokenizer.json"
e.FILES={e.MODEL_PATH:118308185,e.TOKENIZER_PATH:17082730}
# Converter file pointer pinned by repository revision. First actual download
# records model SHA256; exact same tokenizer blob/bytes as the original.
e.EXPECTED_SHA={e.TOKENIZER_PATH:"0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"}
if __name__=="__main__":
    try: e.main()
    except Exception:
        import traceback
        print("::error::Quantized CPU compatibility failure: "+" | ".join(traceback.format_exc().splitlines()[-8:]),flush=True)
        raise
