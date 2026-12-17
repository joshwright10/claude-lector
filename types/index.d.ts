export type View = {
  state: 'idle' | 'playing' | 'paused' | 'done'
  pos: number
  total: number
  isFinal: boolean
  speed: number
  idx: number // the sentence being read
  frac: number // how far through it, 0 to 1
  queued: boolean // waiting for another session's reading to finish
}

export type Outline = { text: string; spans: ([number, number, boolean] | null)[] } | null

declare module 'claude-code' {
  interface PluginState {
    'lector': { answer: string | null; parts: string[]; view: View; isAuto: boolean; speedOverride: number | null; outline: Outline; isPersonTurn: boolean }
  }
}
