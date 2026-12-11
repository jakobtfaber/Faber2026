from casatasks import applycal
applycal(vis='voltage-full.ms',gaintable=['../230325aaag/230325aaag.B0'],interp=['nearest'],calwt=True,flagbackup=True)
print('CALIBRATION COMPLETE')
