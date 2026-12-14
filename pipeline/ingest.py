import rws_waterinfo as rw
from rws_waterinfo import waterkwaliteit as wk


analyse = wk.analyse("examples/data/chemie_voorbeeld.csv.gz", rapportagegrens="half")
pfas = analyse.pfas["samenvatting"] 


