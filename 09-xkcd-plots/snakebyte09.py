# Snake_Byte[9]: XKCD Plots
import matplotlib.pyplot as plt
import numpy as np

with plt.xkcd():
    plt.figure()
    plt.plot(np.sin(np.linspace(0, 10)))
    plt.plot(np.sin(np.linspace(10, 20)))
    plt.title('Sorta Lissajous')
    plt.savefig("sorta_lissajous.png", dpi=120)

with plt.xkcd():
    # Based on "Stove Ownership" from XKCD by Randall Munroe
    # https://xkcd.com/418/

    fig = plt.figure()
    ax = fig.add_axes((0.1, 0.2, 0.8, 0.7))
    ax.spines.right.set_color('none')
    ax.spines.top.set_color('none')
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_ylim([-30, 10])

    data = np.ones(100)
    data[70:] -= np.arange(30)

    ax.annotate(
        'THE DAY I TRIED TO CREATE \nAN INTEROPERABLE SOLTUION\nIN HEALTH IT',
        xy=(70, 1), arrowprops=dict(arrowstyle='->'), xytext=(15, -10))

    ax.plot(data)

    ax.set_xlabel('time')
    ax.set_ylabel('MY OVERALL MENTAL SANITY')
    fig.text(
        0.5, 0.05,
        '"Stove Ownership" from xkcd by Randall Munroe',
        ha='center')
    fig.savefig("interoperable_sanity.png", dpi=120)

plt.show()
