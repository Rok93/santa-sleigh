export type TokenTotal = number

declare module 'claude-code' {
  interface PluginState {
    'santa-sleigh': { tokens: TokenTotal }
  }
}
