import asyncio
import io

import av
from av.audio.resampler import AudioResampler
from gtts import gTTS
from pipecat.services.tts_service import (
    TTSAudioRawFrame,
    TTSService,
    TTSStartedFrame,
    TTSStoppedFrame,
)


def build_gtts_service(lang: str = 'vi', slow: bool = False, sample_rate: int = 24000):
    class GTTSTTSService(TTSService):
        def __init__(self, **kwargs):
            super().__init__(sample_rate=sample_rate, **kwargs)

        async def run_tts(self, text: str, context_id: str):
            buf = io.BytesIO()
            await asyncio.to_thread(lambda: gTTS(text=text, lang=lang, slow=slow).write_to_fp(buf))
            mp3_bytes = buf.getvalue()
            with av.open(io.BytesIO(mp3_bytes), format="mp3") as container:
                stream = next(s for s in container.streams if s.type == "audio")
                resampler = AudioResampler(format="s16", layout="mono", rate=sample_rate)
                yield TTSStartedFrame(context_id=context_id)
                for packet in container.demux(stream):
                    for frame in packet.decode():
                        for rf in resampler.resample(frame):
                            pcm = rf.to_ndarray().astype("<i2").tobytes()
                            if pcm:
                                yield TTSAudioRawFrame(
                                    audio=pcm, sample_rate=sample_rate,
                                    num_channels=1, context_id=context_id,
                                )
                for rf in resampler.resample(None):
                    pcm = rf.to_ndarray().astype("<i2").tobytes()
                    if pcm:
                        yield TTSAudioRawFrame(
                            audio=pcm, sample_rate=sample_rate,
                            num_channels=1, context_id=context_id,
                        )
                yield TTSStoppedFrame(context_id=context_id)
    return GTTSTTSService()

# ponytail: skipped error reporting in yield chain, add on production quality.
