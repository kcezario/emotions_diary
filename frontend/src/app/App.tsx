import Box from '@mui/material/Box'
import CssBaseline from '@mui/material/CssBaseline'
import Typography from '@mui/material/Typography'

/**
 * E0 App shell placeholder — no product screens or domain routes.
 * Visual theming beyond MUI defaults waits on contrato-visual (CV-*) in later epics.
 */
export function App() {
  return (
    <>
      <CssBaseline />
      <Box
        component="main"
        sx={{
          minHeight: '100vh',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 1,
          px: 2,
        }}
      >
        <Typography component="h1" variant="h4">
          Emotions Diary
        </Typography>
        <Typography color="text.secondary" variant="body1">
          Frontend scaffold (E0) — product UI comes in later epics.
        </Typography>
      </Box>
    </>
  )
}
