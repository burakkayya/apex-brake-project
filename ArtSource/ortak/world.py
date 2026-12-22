"""python world.py <project klasörü> : ortak yarış setinin 12 modeli yan yana (main.asm). Bu sette araç yoktur."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "props"))
import props
props.main(props.ALL, "Yarış seti", props.PLACES)
