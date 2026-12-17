import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { View } from '../types'

const SPEEDS = [1, 1.2, 1.5, 2]
const IDLE: View = { state: 'idle', pos: 0, total: 0, isFinal: false, speed: 1.2, idx: 0, frac: 0, queued: false }
const answer = atom({ plugin: 'lector', key: 'answer' } as const, null)
// The text of every main-loop step since the person's last message: the whole reply, which can span several turns.
const parts = atom({ plugin: 'lector', key: 'parts' } as const, [] as string[])
const view = atom({ plugin: 'lector', key: 'view' } as const, IDLE)
// Set by the Speed button; null means the "speed" setting applies.
const speedOverride = atom({ plugin: 'lector', key: 'speedOverride' } as const, null)
// Per session: every new session starts with auto-read off.
const isAuto = atom({ plugin: 'lector', key: 'isAuto' } as const, false)
// Where each sentence being read sits in the reply's Markdown, for following along in the transcript.
const outline = atom({ plugin: 'lector', key: 'outline' } as const, null)
// Whether the current turn was started by the person (not by an agent or task notification).
const isPersonTurn = atom({ plugin: 'lector', key: 'isPersonTurn' } as const, true)

// Nerd Font glyphs: md-play, md-pause, md-stop, md-skip_previous, md-skip_next, md-chevron_double_left/right.
const GLYPHS = {
  play: '\u{F040A}', pause: '\u{F03E4}', stop: '\u{F04DB}',
  prevSentence: '\u{F04AE}', nextSentence: '\u{F04AD}',
  prevLine: '\u{F013D}', nextLine: '\u{F013E}', speed: '\u{F04C5}', toggleOn: '\u{F0521}', toggleOff: '\u{F0522}',
}
// The Lector mark (docs/brand/exports/png/mark-128.png), inline so the row needs no file read.
const MARK_PNG =
  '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'
let hasIcons = true
// The settings from /config (plugin.json userConfig); a change there reloads the module.
let voice = 'bm_fable'
let defaultSpeed = 1.2
let isDictationPause = true
let isStopOnMessage = true
let followMode = 'sentence' // sentence: highlight and cursor; cursor: cursor only; off
let lastSpaceAt = 0
let lastDictationAt = 0

const NAV = [
  { key: 'prev-line', glyph: GLYPHS.prevLine, text: 'Line', plain: '< Line', unit: 'line', direction: 'prev' },
  { key: 'prev-sentence', glyph: GLYPHS.prevSentence, text: 'Sentence', plain: '< Sentence', unit: 'sentence', direction: 'prev' },
  { key: 'next-sentence', glyph: GLYPHS.nextSentence, text: 'Sentence', plain: 'Sentence >', unit: 'sentence', direction: 'next' },
  { key: 'next-line', glyph: GLYPHS.nextLine, text: 'Line', plain: 'Line >', unit: 'line', direction: 'next' },
]

const mmss = (s: number) =>
  `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

// Runs one player command and stores the state it reports. A failure shows as idle.
async function ctl($: EngineInterface, args: string[], text?: string) {
  let reply: Record<string, unknown> = {}
  const speed = (await read($, speedOverride)) ?? defaultSpeed
  let next: View = { ...IDLE, speed }
  try {
    const env = await $.process.hookEnv()
    const ran = await $.process.run(
      ['python3', '-I', `${env.CLAUDE_PLUGIN_ROOT}/player/player.py`, ...args],
      {
        stdin: text,
        timeoutMs: 15000,
        env: { LECTOR_VOICE: voice, LECTOR_SPEED: String(speed), LECTOR_SESSION: env.CLAUDE_CODE_SESSION_ID ?? '' },
      },
    )
    reply = JSON.parse(ran.stdout)
    const { error, spans, ...status } = reply
    if (error) $.ui.toast(String(error))
    next = { ...next, ...status }
  } catch {
    // keep the idle view
  }
  await update($, view, () => next)

  return reply
}

// Starts reading and records where its sentences sit in the text, so the transcript can follow along.
async function startReading($: EngineInterface, text: string) {
  await ctl($, ['speak'], text)
  const out = await ctl($, ['outline'])
  if (Array.isArray(out.spans)) await update($, outline, () => ({ text, spans: out.spans as never }))
}

// The block split around the sentence being read, with a cursor at the word being read. Null leaves the block as it is.
async function followParts($: EngineInterface, block: string) {
  if (followMode === 'off') return null
  const v = await read($, view)
  const o = await read($, outline)
  if ((v.state !== 'playing' && v.state !== 'paused') || o === null) return null
  const base = block.indexOf(o.text)
  const span = o.spans[v.idx]
  if (base < 0 || !span) return null
  const sentence = block.slice(base + span[0], base + span[1])
  const space = sentence.lastIndexOf(' ', Math.floor((v.frac ?? 0) * sentence.length))
  const at = space < 0 ? 0 : space + 1

  return {
    before: block.slice(0, base + span[0]),
    marked: `${sentence.slice(0, at)}\u25B8${sentence.slice(at)}`,
    after: block.slice(base + span[1]),
  }
}

// Dictation streams its words into the prompt (origin "engine") and sends no key events while you hold space.
// Reading resumes once the dictated text has been quiet this long; pauses in speech can last 2 to 3 s.
const DICTATION_QUIET_MS = 4000
function resumeWhenQuiet($: EngineInterface, pausedAt: number) {
  $.clock.after(500, async () => {
    const lastActivity = Math.max(pausedAt, lastSpaceAt, lastDictationAt)
    if ((await $.clock.now()) - lastActivity < DICTATION_QUIET_MS) return resumeWhenQuiet($, pausedAt)
    if ((await read($, view)).state === 'paused') await ctl($, ['resume'])
  })
}

export const register: Register = (on, options) => {
  hasIcons = options.icons !== 'off'
  voice = typeof options.voice === 'string' ? options.voice : 'bm_fable'
  defaultSpeed = Number(options.speed) || 1.2
  isDictationPause = options.pauseOnDictation !== 'off'
  isStopOnMessage = options.stopOnMessage !== 'off'
  followMode = typeof options.followAlong === 'string' ? options.followAlong : 'sentence'

  on('session.start', async ($, e, next) => {
    $.clock.every(750, async () => {
      const state = (await read($, view)).state
      if (state === 'playing' || state === 'paused') await ctl($, ['status'])
    })

    return next(e)
  })

  // Keeps the new reply and resets the player, so the band offers Speak for it. Speaking starts when a button is pressed.
  // A message the person types ends the reading. Agent and task notifications do not.
  on('prompt.submit', async ($, e, next) => {
    try {
      const { state } = await read($, view)
      const isPerson = (e.origin.kind === 'composer' || e.origin.kind === 'bridge') && !e.isMeta
      await update($, isPersonTurn, () => isPerson)
      if (isPerson) await update($, parts, () => [])
      if (isStopOnMessage && isPerson && (state === 'playing' || state === 'paused')) await ctl($, ['stop'])
    } catch {
      // never block the message
    }

    return next(e)
  })

  // Collects the text of each step, so a reply split by tool calls or agent notifications is kept whole.
  on('turn.step', async function* ($, e, next) {
    const res = yield* next(e)
    try {
      if (!e.agentId && res.answer.trim()) await update($, parts, was => [...was, res.answer.trim()])
    } catch {
      // never break the step
    }

    return res
  })

  on('turn.complete', async ($, e, next) => {
    if (!e.agentId && e.reason === 'answer' && e.answer.trim()) {
      const all = await read($, parts)
      const last = e.answer.trim()
      // Falls back to the final answer alone if the steps were not seen.
      const whole = all.length > 0 && all[all.length - 1] === last ? all.join('\n\n') : [...all, last].join('\n\n')
      await update($, answer, () => whole)
      const { state } = await read($, view)
      // A reply to a notification leaves a reading in progress alone.
      if (!(await read($, isPersonTurn)) && (state === 'playing' || state === 'paused')) return next(e)
      // speak replaces any reading in progress; stop alone resets the band for a manual Speak
      await (await read($, isAuto) ? startReading($, whole) : ctl($, ['stop']))
    }

    return next(e)
  })

  on('prompt.change', async ($, e, next) => {
    if (e.origin.kind === 'engine') lastDictationAt = await $.clock.now()

    return next(e)
  })

  // Holding the spacebar to dictate repeats the key a few milliseconds apart; typing never does.
  on('ui.key', { component: 'Prompt' }, async ($, e, next) => {
    if (isDictationPause && (e.key === ' ' || e.key === 'space')) {
      const now = await $.clock.now()
      const isHeld = now - lastSpaceAt < 150
      lastSpaceAt = now
      if (isHeld) {
        $.clock.after(0, async () => {
          if ((await read($, view)).state !== 'playing') return
          await ctl($, ['pause'])
          $.ui.toast('Lector paused for dictation. It resumes when you stop talking.')
          resumeWhenQuiet($, now)
        })
      }
    }

    return next(e)
  })

  // Follow along: the message being read gets a cursor at the current word.
  on('ui.render', { component: 'AssistantMessage' }, async ($, e, next) => {
    const parts = await followParts($, e.props.text)
    if (parts === null) return next(e)
    const { before, marked, after } = parts
    // Inline code is the one coloured style Markdown gives; it cannot hold marks, so they are dropped while the sentence is active.
    const isCode = followMode === 'sentence' && !/[|<>\n]/.test(marked)
    const flat = marked.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[`*~]/g, '')
    const shown = isCode ? `\`${flat}\`` : marked

    return next({ ...e, props: { ...e.props, text: before + shown + after } })
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const text = await read($, answer)
    const v = await read($, view)

    if (e.props.hasSurvey) {
      return next(e)
    }

    const { Box, Button, Text, Image } = $.ui.resolve(e)
    const speed = (await read($, speedOverride)) ?? defaultSpeed
    const auto = await read($, isAuto)
    const isActive = v.state === 'playing' || v.state === 'paused'
    const status = isActive
      ? `${v.queued ? 'Waiting for another reading' : v.state === 'paused' ? 'Paused' : 'Reading'} ${mmss(v.pos)} / ${mmss(v.total)}${v.isFinal ? '' : '+'}`
      : v.state === 'done'
        ? 'Finished'
        : text === null
          ? 'Ready'
          : 'Last reply ready'

    const g = (glyph: string) => (hasIcons ? `${glyph} ` : '')

    return (
      <Box>
        {/* Terminals that cannot draw pictures show the alt text instead. */}
        {Image ? <Image source={{ png: MARK_PNG }} columns={2} rows={1} alt="Lector" /> : <Text color="green" bold>Lector</Text>}
        <Text color="green" bold>
          {' '}-&gt;{' '}
        </Text>
        <Text dimColor>{status} </Text>
        {!isActive && text !== null && (
          <Button key="speak" label={`${g(GLYPHS.play)}Speak`} onPress={() => startReading($, text)} />
        )}
        {v.state === 'playing' && (
          <Button key="pause" label={`${g(GLYPHS.pause)}Pause`} onPress={() => ctl($, ['pause'])} />
        )}
        {v.state === 'paused' && !v.queued && (
          <Button key="resume" label={`${g(GLYPHS.play)}Resume`} onPress={() => ctl($, ['resume'])} />
        )}
        {(isActive || v.state === 'done') &&
          NAV.map(n => (
            <Button
              key={n.key}
              label={hasIcons ? `${n.glyph} ${n.text}` : n.plain}
              onPress={() => ctl($, ['step', n.unit, n.direction])}
            />
          ))}
        {isActive && (
          <Button key="stop" onPress={() => ctl($, ['stop'])}>
            <Text color="red">{`${g(GLYPHS.stop)}Stop`}</Text>
          </Button>
        )}
        <Button key="auto" onPress={() => update($, isAuto, was => !was)}>
          {auto ? (
            <Text color="green">{`${g(GLYPHS.toggleOn)}Auto-read on`}</Text>
          ) : (
            <Text dimColor>{`${g(GLYPHS.toggleOff)}Auto-read off`}</Text>
          )}
        </Button>
        <Button
          key="speed"
          label={`${g(GLYPHS.speed)}${speed}x`}
          onPress={() => {
            const at = SPEEDS.findIndex(x => x >= speed)
            const faster = SPEEDS[(at + 1) % SPEEDS.length]
            return update($, speedOverride, () => faster).then(() => ctl($, ['speed', String(faster)]))
          }}
        />
      </Box>
    )
  })
}
