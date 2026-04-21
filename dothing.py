import numpy as np
import matplotlib.pyplot as plt

#we have this big 11000 line data from Kaastra and Mewe (1993)
#this was cited by Draine's ISM book so i think its a pretty authoritative source


# Column	Z	(I3)	Atomic number	[ucd=phys.atmol.number]
# Column	st	(I3)	Ionisation stage of ion BEFORE ionisation (neutral=1 etc.)	[ucd=phys.atmol.ionization]
# Column	s	(I3)	Shell number of primary vacancy (1-7 correspond to K L1 L2 L3 M1 M2 M3)	[ucd=meta.id;instr.plate]
# Column	Delta	(I3)	Number of Auger electrons ejected before emission of the line; the line therefore occurs in the ion with ionisation stage st+Delta+1 (the factor 1 corresponds to the photo-electron)	[ucd=meta.number]
# Column	il	(I3)	Line identification number; labels according to table 1 of the paper. Note that il runs from 1 to 22.	[ucd=meta.id]
# Column	E	(F8.1)	Approximate line energy of the transition; note that often more accurate energies can be found in the literature.	[ucd=phys.energy;phys.atmol.transition]
# Column	omega	(F7.4)	The fluorescence yield omega for this line (number of photons emitted per primary vacancy)	[ucd=phys.emissivity]


def load_bigbezos(jeffbezosbigdata):
  #C(6), O(8), N(7), Ne(10), Mg(12), Si(14), Fe(26)
  #column 1, Z
  elements = [6, 8, 7, 10, 12, 14, 26]
  element_names = ['C', 'O', 'N', 'Ne', 'Mg', 'Si', 'Fe']
  element_arrs  = [[], [], [], [], [], [], []]
  #rows are st, il, delta, E, omega

  ejected_shell = 1 #K shell; column 3, s=1


  #the two transitions; column 4, il = 1, 2
  Kalpha1 = 1 #L2 = 2p1/2 -> K
  Kalpha2 = 2 #L3 = 2p3/2 -> K 

  for i, row in enumerate(jeffbezosbigdata):
    


    Z = int(row[0])
    st = int(row[1])
    s = int(row[2])
    Delta = int(row[3])
    il = int(row[4])
    E = row[5]
    omega = row[6]
    
    # combine Ka1 and Ka2 into a single line with an weighted avg energy and a sum of fluorescence yields; because the lines
    # are very close together so i don't care about the difference
    # and every time there is a row with Ka1 and Ka2, they have the same st and Delta
    # so there isn't really that much information lost by combining them.

    if Z in elements and s == ejected_shell and il == Kalpha1:
      # print("found a Kalpha1 line for element {}".format(Z))
      Krat = 1.0
      if i != len(jeffbezosbigdata) - 1:
        next_row = jeffbezosbigdata[i + 1]
        if int(next_row[4]) == Kalpha2:
          next_E = next_row[5]
          next_omega = next_row[6]
          E = (E * omega + next_E * next_omega) / (omega + next_omega)
          omega = omega + next_omega
          Krat = omega / (omega + next_omega)  #Kalpha1 / (Kalpha1 + Kalpha2)

          curr_element = element_arrs[elements.index(Z)]
          curr_element.append([st, Krat, Delta, E, omega])  
          continue
    

      curr_element = element_arrs[elements.index(Z)]
      curr_element.append([st, Krat, Delta, E, omega])

  return elements, element_names, element_arrs

def int_to_roman(num):
    # Mapping of Roman numeral symbols and their values in descending order
    roman_map = [
        (1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'),
        (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
        (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')
    ]
    
    result = ""
    for value, symbol in roman_map:
        # Use divmod to get the number of times the symbol fits and the remainder
        count, num = divmod(num, value)
        result += symbol * count
    
    return result

def bezosprint(element_names, element_arrs):
  for name, arr in zip(element_names, element_arrs):
    for row in arr:
      st, Krat, Delta, E, omega = row
      initial_ion_roman = "{}{}".format(name, int_to_roman(st))
      final_ion_roman = "{}{}".format(name, int_to_roman(st + Delta + 1)) # auger electrons + photo-electron
      print("{} -> {}: Kα1/(Kα1+Kα2) = {}, E = {} (keV), omega = {} (avg # γ)".format(initial_ion_roman, final_ion_roman, round(Krat,4), round(E/1000,4), round(omega,4)))

def plot_E_vs_ionization(name, arr):
  st_values = []
  E_values = []
  for row in arr:
    st, Krat, Delta, E, omega = row
    st_values.append(st+Delta+1) # the line occurs in the ion with ionisation stage st+Delta+1
    E_values.append(E/1000)

  # plt.stairs(E_values, st_values)
  plt.scatter(st_values, E_values)
  plt.xlabel('Ionization (1 = neutral, etc.)')
  plt.ylabel('Line energy (keV)')
  plt.title('Kα (avg) Line energy vs Ionization for {}'.format(name))
  plt.savefig('{}_E_vs_ionization.png'.format(name))

#i want x-axis to be E, y-axis to be omega, and vertical lines of different colors for ionization
def plot_omega_vs_ionization_and_E(name, arr):
  # prepare data
  if not arr:
    return
  E_vals = []
  omega_vals = []
  ion_stages = []
  for row in arr:
    st, Krat, Delta, E, omega = row
    E_vals.append(E / 1000.0)  # convert to keV for plotting
    omega_vals.append(omega)
    ion_stages.append(st)

  E_vals = np.array(E_vals)
  omega_vals = np.array(omega_vals)
  ion_stages = np.array(ion_stages)

  # continuous colormap across ion stages
  cmap = plt.get_cmap('plasma')
  norm = plt.Normalize(vmin=ion_stages.min(), vmax=ion_stages.max())
  colors = cmap(norm(ion_stages))

  fig, ax = plt.subplots(figsize=(8, 5))
  # draw vertical lines from 0 to omega at x=E, colored by ion stage
  ax.vlines(E_vals, 0, omega_vals, colors=colors, linewidth=2, alpha=0.9)

  # add small marker at top of each line for visibility
  ax.scatter(E_vals, omega_vals, c=colors, s=20, edgecolors='k', linewidth=0.3)

  # add continuous colorbar for ionization stages
  from matplotlib.cm import ScalarMappable
  sm = ScalarMappable(cmap=cmap, norm=norm)
  sm.set_array([])
  cbar = fig.colorbar(sm, ax=ax)
  cbar.set_label('Initial Ionization')

  ax.set_xlabel('Line energy (keV)')
  ax.set_ylabel('Fluorescence yield ω (avg # γ per ionization)')
  ax.set_title('Fluorescence Kα yield for {}'.format(name))
  # nice padding on x and y limits
  if E_vals.size:
    dx = (E_vals.max() - E_vals.min()) * 0.1 if E_vals.max() > E_vals.min() else 0.1
    ax.set_xlim(E_vals.min() - dx, E_vals.max() + dx)
  if omega_vals.size:
    ax.set_ylim(0, max(omega_vals) * 1.1)
  fig.tight_layout()
  fig.savefig('Ka_summary_{}.png'.format(name))
  return fig, ax

if __name__ == "__main__":
  jeffbezosbigdata = np.loadtxt('table3.txt')
  elements, element_names, element_arrs = load_bigbezos(jeffbezosbigdata)
  # bezosprint(element_names, element_arrs)

  #showing how ionizing an atom changes the energy of the Kα line
  #there are less electrons in outer shells so the electrons in the L and K shell
  #feel a stronger effective nuclear charge so the transition takes more energy
  #(hidden behind a lot of complicated quantum chemistry)
  plot_E_vs_ionization('Fe', element_arrs[elements.index(26)])

  
  for name, arr in zip(element_names, element_arrs):
    plot_omega_vs_ionization_and_E(name, arr)


