from functools import lru_cache
from urllib.request import urlopen
import numpy as np
import faiss


bot_personas = {
    "Bot_A": """
    I believe AI and crypto will solve all human problems.
    I am highly optimistic about technology, Elon Musk,
    and space exploration. I dismiss regulatory concerns.
    """,

    "Bot_B": """
    I believe late-stage capitalism and tech monopolies
    are destroying society. I am highly critical of AI,
    social media, and billionaires. I value privacy and nature.
    """,

    "Bot_C": """
    I strictly care about markets, interest rates,
    trading algorithms, and making money.
    I speak in finance jargon and view everything through ROI.
    """
}


BASE = 'https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41/'


@lru_cache(maxsize=1)
def encoder():
    import onnxruntime as ort
    from tokenizers import Tokenizer
    with urlopen(BASE + 'tokenizer.json', timeout=15) as res:
        tok = Tokenizer.from_str(res.read().decode())
    tok.enable_padding()
    tok.enable_truncation(max_length=256)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    with urlopen(BASE + 'onnx/model_quint8_avx2.onnx', timeout=45) as res:
        model = ort.InferenceSession(res.read(), opts, providers=['CPUExecutionProvider'])
    return tok, model


def route_post_to_bots(topic, threshold=0.3):
    tok, model = encoder()
    batch = tok.encode_batch([topic, *bot_personas.values()])
    ids = np.array([b.ids for b in batch], dtype=np.int64)
    mask = np.array([b.attention_mask for b in batch], dtype=np.int64)
    inputs = dict(input_ids=ids, attention_mask=mask, token_type_ids=np.zeros_like(ids))
    hidden = model.run(None, {x.name: inputs[x.name] for x in model.get_inputs()})[0]
    vectors = ((hidden * mask[..., None]).sum(1) / mask.sum(1)[:, None]).astype('float32')
    faiss.normalize_L2(vectors)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors[1:])
    scores, indices = index.search(vectors[:1], 3)
    return [dict(bot_id=list(bot_personas)[i], similarity=round(float(s), 3))
            for i, s in zip(indices[0], scores[0]) if s >= threshold]
