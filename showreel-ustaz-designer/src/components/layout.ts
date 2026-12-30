import { useVideoConfig } from 'remotion';

/** Saiz kanvas semasa. v(l, p) memilih nilai landskap (1920x1080) atau potret (1080x1920). */
export const useLayout = () => {
  const { width: W, height: H } = useVideoConfig();
  const P = H > W;
  return { W, H, P, v: <T,>(l: T, p: T): T => (P ? p : l) };
};
