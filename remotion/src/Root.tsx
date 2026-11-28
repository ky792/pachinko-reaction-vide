import {Composition, Still} from 'remotion';
import {NewsOpening} from './NewsOpening';
import {NewsEpisode, calculateEpisodeMetadata} from './NewsEpisode';
import {KyukeiEpisode, calculateKyuMetadata} from './KyukeiEpisode';
import {NewsEpisode03, calculateNews03sMetadata} from './NewsEpisode03';
import {NewsThumb03} from './NewsThumb03';
import {NagibakuEndingPreview, ENDING_CARD_FRAMES} from './common/NagibakuEnding';
import {ShanfroEpisode2, SHANFRO2_FRAMES} from './labui/ShanfroEpisode2';
import {ShanfroThumb} from './labui/ShanfroThumb';
import {ShanfroThumbCenter} from './labui/ShanfroThumbCenter';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="NewsOpening"
        component={NewsOpening}
        durationInFrames={450}
        fps={30}
        width={1920}
        height={1080}
      />
      {/* ニュース回 第2回（キャッシュレス）完成版。尺は音声から自動で決まる */}
      <Composition
        id="News02"
        component={NewsEpisode}
        durationInFrames={2400}
        fps={30}
        width={1920}
        height={1080}
        calculateMetadata={calculateEpisodeMetadata}
      />
      {/* ナギバクの休憩室 #1（スロットって複雑すぎひん？）。尺は音声から自動 */}
      <Composition
        id="Kyu001"
        component={KyukeiEpisode}
        durationInFrames={2400}
        fps={30}
        width={1920}
        height={1080}
        calculateMetadata={calculateKyuMetadata}
      />
      {/* ニュース回 第3回（YOUTOPYA）。前回（News02）と同じニュース番組の画面。尺は音声から自動 */}
      <Composition
        id="News03"
        component={NewsEpisode03}
        durationInFrames={2400}
        fps={30}
        width={1920}
        height={1080}
        calculateMetadata={calculateNews03sMetadata}
      />
      {/* ニュース回#03 のサムネイル（1280×720） */}
      <Still id="News03Thumb" component={NewsThumb03} width={1280} height={720} />
      <Still id="Shanfro2Thumb" component={ShanfroThumb} width={1280} height={720} />
      <Still id="Shanfro2ThumbC" component={ShanfroThumbCenter} width={1280} height={720} />
      {/* 新台解説：eシャングリラ・フロンティア（研究所UI版 v2・新背景） */}
      <Composition id="Shanfro2" component={ShanfroEpisode2} durationInFrames={SHANFRO2_FRAMES} fps={30} width={1920} height={1080} />
      {/* 全動画共通のエンディング（確認用） */}
      <Composition id="NagibakuEnding" component={NagibakuEndingPreview} durationInFrames={ENDING_CARD_FRAMES} fps={30} width={1920} height={1080} />
    </>
  );
};
