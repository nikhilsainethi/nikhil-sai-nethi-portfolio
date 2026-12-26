import type { Track } from "@/lib/journey";
import oceanTrack from "@/public/journey/across-the-ocean/track.json";
import cargoTrack from "@/public/journey/cargo/track.json";
import signalTrack from "@/public/journey/first-signal/track.json";
import forestTrack from "@/public/journey/forest/track.json";
import lookoutTrack from "@/public/journey/lookout/track.json";
import cityTrack from "@/public/journey/machine-city/track.json";

/** Where the things you can open are in every frame of each place's film. Written with the films. */
export const TRACKS = [forestTrack, signalTrack, oceanTrack, cargoTrack, lookoutTrack, cityTrack] as unknown as Track[];
