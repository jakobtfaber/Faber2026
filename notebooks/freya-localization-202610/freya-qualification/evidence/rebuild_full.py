from casatasks import split,applycal
split(vis='/media/ubuntu/data/localization_processing/230325aaag/230325aaag_full.ms',outputvis='voltage-full-rebuilt.ms',datacolumn='data',keepflags=True)
applycal(vis='voltage-full-rebuilt.ms',gaintable=['../230325aaag/230325aaag.B0'],interp=['nearest'],calwt=True,flagbackup=True)
print('REBUILT AND CALIBRATED',flush=True)
