# import json
# import whisper

# model = whisper.load_model("large-v2")

# result = model.transcribe(
#     audio="audios/output.mp3",
#     language="hindi",
#     task="translate",
#     word_timestamps=False
# )

# chunks = []

# for segment in result["segments"]:
#     chunks.append({
#         "start": segment["start"],
#         "end": segment["end"],
#         "text": segment["text"]
#     })

# print(chunks)   # optional

# # ✅ Correct place (outside loop)
# with open("output_chunks.json", "w") as f:
#     json.dump(chunks, f)
