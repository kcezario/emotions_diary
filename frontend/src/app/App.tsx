import Box from '@mui/material/Box'
import CssBaseline from '@mui/material/CssBaseline'
import Typography from '@mui/material/Typography'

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
          This application is under construction.
        </Typography>
      </Box>
    </>
  )
}
