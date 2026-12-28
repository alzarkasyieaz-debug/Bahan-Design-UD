import { Composition } from 'remotion';
import { Video } from './Video';
import { DURATION, FPS } from './theme';

export const Root = () => (
  <>
    <Composition id="UDStudioAcademy" component={Video} width={1080} height={1080} fps={FPS} durationInFrames={DURATION} />
    <Composition id="UDStudioAcademyPotret" component={Video} width={1080} height={1920} fps={FPS} durationInFrames={DURATION} />
  </>
);
